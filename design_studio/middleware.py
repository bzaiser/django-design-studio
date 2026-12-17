from __future__ import annotations

from django.contrib.auth.models import Group

from .security import run_security_guard

SESSION_PREVIEW_ROLE_KEY = "ds_preview_role"

_BYPASS_PREFIXES = (
    "/admin/",
    "/design-studio/",
)


class _PreviewGroupsManager:
    """Read-only manager proxy exposing only the single previewed Django Group."""

    def __init__(self, group: Group):
        self._group = group

    def _qs(self):
        return Group.objects.filter(pk=self._group.pk)

    def all(self):
        return self._qs()

    def filter(self, *args, **kwargs):
        return self._qs().filter(*args, **kwargs)

    def exclude(self, *args, **kwargs):
        return self._qs().exclude(*args, **kwargs)

    def values(self, *fields, **expressions):
        return self._qs().values(*fields, **expressions)

    def values_list(self, *fields, **kwargs):
        return self._qs().values_list(*fields, **kwargs)

    def exists(self) -> bool:
        return True

    def count(self) -> int:
        return 1

    def first(self):
        return self._group

    def __iter__(self):
        return iter([self._group])

    def __len__(self) -> int:
        return 1


class RolePreviewUserProxy:
    """ORM-compatible proxy presenting an admin as a regular user in a single Group."""

    _ds_is_role_preview = True

    def __init__(self, real_user, group: Group):
        object.__setattr__(self, "_ds_real_user", real_user)
        object.__setattr__(self, "_ds_preview_group", group)
        object.__setattr__(self, "_ds_preview_role", group.name)
        object.__setattr__(self, "_ds_groups_mgr", _PreviewGroupsManager(group))
        object.__setattr__(self, "_ds_perm_cache", None)

    @property
    def __class__(self):
        return self._ds_real_user.__class__

    @property
    def is_authenticated(self) -> bool:
        return True

    @property
    def is_anonymous(self) -> bool:
        return False

    @property
    def is_active(self) -> bool:
        return True

    @property
    def is_staff(self) -> bool:
        return False

    @property
    def is_superuser(self) -> bool:
        return False

    @property
    def groups(self) -> _PreviewGroupsManager:
        return self._ds_groups_mgr

    def get_group_permissions(self, obj=None) -> set[str]:
        if obj is not None:
            return set()
        cache = object.__getattribute__(self, "_ds_perm_cache")
        if cache is None:
            group = object.__getattribute__(self, "_ds_preview_group")
            perms = group.permissions.select_related("content_type").values_list(
                "content_type__app_label", "codename"
            )
            cache = {f"{app}.{code}" for app, code in perms}
            object.__setattr__(self, "_ds_perm_cache", cache)
        return set(cache)

    def get_all_permissions(self, obj=None) -> set[str]:
        return self.get_group_permissions(obj=obj)

    def has_perm(self, perm: str, obj=None) -> bool:
        if obj is not None:
            return False
        return perm in self.get_group_permissions()

    def has_perms(self, perm_list, obj=None) -> bool:
        return all(self.has_perm(p, obj=obj) for p in perm_list)

    def has_module_perms(self, app_label: str) -> bool:
        prefix = f"{app_label}."
        return any(p.startswith(prefix) for p in self.get_group_permissions())

    def save(self, *args, **kwargs):
        raise RuntimeError("Cannot save RolePreviewUserProxy.")

    def __getattr__(self, name: str):
        return getattr(object.__getattribute__(self, "_ds_real_user"), name)

    def __eq__(self, other) -> bool:
        real = object.__getattribute__(self, "_ds_real_user")
        if isinstance(other, RolePreviewUserProxy):
            return real == object.__getattribute__(other, "_ds_real_user")
        return real == other

    def __hash__(self) -> int:
        return hash(object.__getattribute__(self, "_ds_real_user"))

    def __str__(self) -> str:
        return str(object.__getattribute__(self, "_ds_real_user"))

    def __repr__(self) -> str:
        role = object.__getattribute__(self, "_ds_preview_role")
        return f"<RolePreviewUserProxy role={role!r}>"


class RolePreviewMiddleware:
    """Allows staff/superusers to preview app dashboards/menus as another Django Group."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user = getattr(request, "user", None)
        session = getattr(request, "session", None)
        role_name = (session.get(SESSION_PREVIEW_ROLE_KEY) or "").strip() if session is not None else ""

        if role_name:
            is_real_admin = bool(
                user
                and getattr(user, "is_authenticated", False)
                and (getattr(user, "is_staff", False) or getattr(user, "is_superuser", False))
            )
            if not is_real_admin:
                session.pop(SESSION_PREVIEW_ROLE_KEY, None)
            else:
                group = Group.objects.filter(name=role_name).first()
                if group is None:
                    session.pop(SESSION_PREVIEW_ROLE_KEY, None)
                else:
                    request._ds_real_user = user
                    request._ds_preview_role = group.name
                    path = getattr(request, "path_info", "") or getattr(request, "path", "") or ""
                    if not path.startswith(_BYPASS_PREFIXES):
                        request.user = RolePreviewUserProxy(user, group)

        return run_security_guard(request, self.get_response)


class SecurityGuardMiddleware:
    """Central runtime security middleware (Open-Redirect guard, headers, login rate-limit)."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        return run_security_guard(request, self.get_response)
