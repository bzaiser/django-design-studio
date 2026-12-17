from __future__ import annotations

import hashlib
import logging
from urllib.parse import unquote

from django.conf import settings
from django.core.cache import cache
from django.http import HttpResponse, HttpResponseNotAllowed, HttpResponseRedirect
from django.utils.http import url_has_allowed_host_and_scheme

logger = logging.getLogger("design_studio.security")

_REDIRECT_STATUS_CODES = frozenset({301, 302, 303, 307, 308})
_UNSAFE_METHODS = frozenset({"TRACE", "TRACK"})
_DEFAULT_LOGIN_PATHS = ("/login/", "/accounts/login/", "/admin/login/")


def _cfg(name: str, default):
    return getattr(settings, name, default)


def is_security_guard_enabled() -> bool:
    return bool(_cfg("DS_SECURITY_GUARD_ENABLED", True))


def get_client_ip(request) -> str:
    if _cfg("DS_SECURITY_TRUST_XFF", True):
        xff = (request.META.get("HTTP_X_FORWARDED_FOR") or "").strip()
        if xff:
            first = xff.split(",")[0].strip()
            if first:
                return first
    return (request.META.get("REMOTE_ADDR") or "unknown").strip() or "unknown"


def _allowed_redirect_hosts(request) -> set[str]:
    hosts: set[str] = set()
    try:
        host = request.get_host()
        if host:
            hosts.add(host)
    except Exception:
        pass
    extra = _cfg("DS_ALLOWED_REDIRECT_HOSTS", ()) or ()
    for h in extra:
        clean = (h or "").strip()
        if clean:
            hosts.add(clean)
    return hosts


def is_safe_redirect_url(request, url: str) -> bool:
    """Return True if url is a safe relative or allowed-host redirect target."""
    if not url or not isinstance(url, str):
        return False
    cleaned = url.strip()
    if not cleaned:
        return False
    if "\r" in cleaned or "\n" in cleaned:
        return False
    # Reject backslash tricks like /\evil.com, \\evil.com or percent-encoded /%5Cevil.com
    path_part = cleaned.split("?", 1)[0]
    if "\\" in path_part or "\\" in unquote(path_part):
        return False
    return url_has_allowed_host_and_scheme(
        url=cleaned,
        allowed_hosts=_allowed_redirect_hosts(request),
        require_https=False,
    )


def safe_redirect(request, url: str | None, fallback: str = "/") -> HttpResponseRedirect:
    """Redirect to url only if it is safe; otherwise redirect to fallback."""
    target = (url or "").strip()
    if target and is_safe_redirect_url(request, target):
        return HttpResponseRedirect(target)
    return HttpResponseRedirect(fallback)


def allow_external_redirect(response):
    """Explicitly mark a redirect response as allowed to target an external host."""
    response._ds_allow_external_redirect = True
    return response


def enforce_safe_redirect_response(request, response):
    """Inspect 3xx responses and neutralize unexpected external Location targets."""
    mode = str(_cfg("DS_OPEN_REDIRECT_MODE", "enforce") or "enforce").strip().lower()
    if mode == "off":
        return response
    if getattr(response, "status_code", None) not in _REDIRECT_STATUS_CODES:
        return response
    if getattr(response, "_ds_allow_external_redirect", False):
        return response
    location = response.get("Location") if hasattr(response, "get") else None
    if not location:
        return response
    if is_safe_redirect_url(request, location):
        return response

    path = getattr(request, "path", "")
    ip = get_client_ip(request)
    if mode == "report_only":
        logger.warning(
            "External redirect observed [report_only] path=%s location=%r ip=%s",
            path,
            location,
            ip,
        )
        return response

    logger.warning(
        "Blocked external redirect [enforce] path=%s location=%r ip=%s",
        path,
        location,
        ip,
    )
    response["Location"] = "/"
    return response


def apply_security_headers(response):
    """Apply baseline HTTP security headers without overwriting explicit view headers."""
    if not _cfg("DS_SECURITY_HEADERS_ENABLED", True):
        return response
    response.setdefault("X-Content-Type-Options", "nosniff")
    response.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    response.setdefault("X-Frame-Options", "SAMEORIGIN")
    response.setdefault("Cross-Origin-Opener-Policy", "same-origin")
    perm_policy = _cfg("DS_SECURITY_PERMISSIONS_POLICY", "camera=(), microphone=(), geolocation=()")
    if perm_policy:
        response.setdefault("Permissions-Policy", perm_policy)
    return response


def _is_login_post(request) -> bool:
    if getattr(request, "method", "").upper() != "POST":
        return False
    raw_paths = _cfg("DS_LOGIN_PATHS", _DEFAULT_LOGIN_PATHS) or _DEFAULT_LOGIN_PATHS
    req_path = (getattr(request, "path_info", None) or getattr(request, "path", "") or "").rstrip("/") + "/"
    for p in raw_paths:
        norm = (p or "").strip().rstrip("/") + "/"
        if norm != "/" and req_path == norm:
            return True
    return False


def _login_rl_key(request) -> str:
    ip = get_client_ip(request)
    ip_hash = hashlib.sha256(ip.encode("utf-8")).hexdigest()[:24]
    return f"ds_sec_login_fail:{ip_hash}"


def check_login_rate_limit(request) -> HttpResponse | None:
    """Return 429 response if IP exceeded failed login attempts, else None."""
    if not _cfg("DS_LOGIN_RATE_LIMIT_ENABLED", True):
        return None
    if not _is_login_post(request):
        return None
    max_attempts = int(_cfg("DS_LOGIN_RATE_LIMIT_MAX_ATTEMPTS", 10))
    if max_attempts <= 0:
        return None
    key = _login_rl_key(request)
    attempts = int(cache.get(key) or 0)
    if attempts >= max_attempts:
        window = int(_cfg("DS_LOGIN_RATE_LIMIT_WINDOW", 900))
        logger.warning(
            "Login rate limit exceeded path=%s ip=%s attempts=%d",
            getattr(request, "path", ""),
            get_client_ip(request),
            attempts,
        )
        resp = HttpResponse(
            "Zu viele fehlgeschlagene Anmeldeversuche. Bitte warten Sie einige Minuten und versuchen Sie es erneut.",
            status=429,
            content_type="text/plain; charset=utf-8",
        )
        resp["Retry-After"] = str(window)
        return resp
    return None


def record_login_result(request, response) -> None:
    """Increment failed login counter on failed POST login; clear on successful login."""
    if not _cfg("DS_LOGIN_RATE_LIMIT_ENABLED", True):
        return
    if not _is_login_post(request):
        return
    key = _login_rl_key(request)
    user = getattr(request, "user", None)
    status = getattr(response, "status_code", 200)
    if user is not None and getattr(user, "is_authenticated", False) and status in _REDIRECT_STATUS_CODES:
        cache.delete(key)
        return
    window = int(_cfg("DS_LOGIN_RATE_LIMIT_WINDOW", 900))
    if cache.get(key) is None:
        cache.set(key, 1, timeout=window)
    else:
        try:
            cache.incr(key)
        except ValueError:
            cache.set(key, int(cache.get(key) or 0) + 1, timeout=window)


def block_unsafe_methods(request) -> HttpResponse | None:
    if getattr(request, "method", "").upper() in _UNSAFE_METHODS:
        return HttpResponseNotAllowed(["GET", "POST", "HEAD", "OPTIONS"])
    return None


def run_security_guard(request, get_response):
    """Execute pre- and post-view security guards once per request."""
    if not is_security_guard_enabled() or getattr(request, "_ds_security_guard_applied", False):
        return get_response(request)

    request._ds_security_guard_applied = True

    blocked = block_unsafe_methods(request)
    if blocked is not None:
        return apply_security_headers(blocked)

    rl_resp = check_login_rate_limit(request)
    if rl_resp is not None:
        return apply_security_headers(rl_resp)

    response = get_response(request)
    record_login_result(request, response)
    enforce_safe_redirect_response(request, response)
    apply_security_headers(response)
    return response
