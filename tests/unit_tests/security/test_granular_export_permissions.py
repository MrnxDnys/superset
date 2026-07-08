# Licensed to the Apache Software Foundation (ASF) under one
# or more contributor license agreements.  See the NOTICE file
# distributed with this work for additional information
# regarding copyright ownership.  The ASF licenses this file
# to you under the Apache License, Version 2.0 (the
# "License"); you may not use this file except in compliance
# with the License.  You may obtain a copy of the License at
#
#   http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing,
# software distributed under the License is distributed on an
# "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY
# KIND, either express or implied.  See the License for the
# specific language governing permissions and limitations
# under the License.

from unittest.mock import MagicMock, patch

from superset.security.manager import SupersetSecurityManager


def test_granular_export_permissions_registered_in_create_custom_permissions(
    app_context: None,
) -> None:
    """Verify that create_custom_permissions registers all granular export perms."""
    from superset.extensions import appbuilder

    sm = SupersetSecurityManager(appbuilder)
    sm.add_permission_view_menu = MagicMock()

    sm.create_custom_permissions()

    calls = [
        (call.args[0], call.args[1])
        for call in sm.add_permission_view_menu.call_args_list
    ]
    assert ("can_export_data", "Superset") in calls
    assert ("can_export_image", "Superset") in calls
    assert ("can_copy_clipboard", "Superset") in calls


def test_sqllab_extra_permission_views_include_export_perms() -> None:
    """Verify SQLLAB_EXTRA_PERMISSION_VIEWS includes granular export perms."""
    assert ("can_export_data", "Superset") in (
        SupersetSecurityManager.SQLLAB_EXTRA_PERMISSION_VIEWS
    )
    assert ("can_copy_clipboard", "Superset") in (
        SupersetSecurityManager.SQLLAB_EXTRA_PERMISSION_VIEWS
    )


def test_gamma_excluded_pvms_excludes_export_data_and_image() -> None:
    """Verify GAMMA_EXCLUDED_PVMS excludes can_export_data and can_export_image."""
    assert ("can_export_data", "Superset") in (
        SupersetSecurityManager.GAMMA_EXCLUDED_PVMS
    )
    assert ("can_export_image", "Superset") in (
        SupersetSecurityManager.GAMMA_EXCLUDED_PVMS
    )


def test_gamma_excluded_pvms_allows_copy_clipboard() -> None:
    """Verify GAMMA_EXCLUDED_PVMS does NOT exclude can_copy_clipboard."""
    assert ("can_copy_clipboard", "Superset") not in (
        SupersetSecurityManager.GAMMA_EXCLUDED_PVMS
    )


def test_is_gamma_pvm_excludes_export_data(app_context: None) -> None:
    """Verify _is_gamma_pvm returns False for can_export_data."""
    from superset.extensions import appbuilder

    sm = SupersetSecurityManager(appbuilder)
    pvm = MagicMock()
    pvm.permission.name = "can_export_data"
    pvm.view_menu.name = "Superset"

    assert sm._is_gamma_pvm(pvm) is False


def test_is_gamma_pvm_excludes_export_image(app_context: None) -> None:
    """Verify _is_gamma_pvm returns False for can_export_image."""
    from superset.extensions import appbuilder

    sm = SupersetSecurityManager(appbuilder)
    pvm = MagicMock()
    pvm.permission.name = "can_export_image"
    pvm.view_menu.name = "Superset"

    assert sm._is_gamma_pvm(pvm) is False


def test_api_key_view_menu_is_admin_only() -> None:
    """Regression test: 'ApiKey' must be in ADMIN_ONLY_VIEW_MENUS.

    FAB registers an ApiKeyApi blueprint when FAB_API_KEY_ENABLED=True.
    Without this guard any Gamma user could reach the API key management
    endpoints.  A rename or removal of the entry would silently re-open
    that access hole.
    """
    assert "ApiKey" in SupersetSecurityManager.ADMIN_ONLY_VIEW_MENUS


def test_semantic_layer_view_menu_is_read_only() -> None:
    """Regression test (SWARM-SUP-PRIVESC-01): 'SemanticLayer' must be in
    READ_ONLY_MODEL_VIEWS.

    A SemanticLayer holds an encrypted connection ``configuration`` and is a
    data-connection-equivalent object (like Database). Writing it is a
    'Manage databases' capability, which the security model reserves for Admin.
    Omitting it from the restriction sets silently grants Gamma write access.
    """
    assert "SemanticLayer" in SupersetSecurityManager.READ_ONLY_MODEL_VIEWS
    # READ_ONLY_MODEL_VIEWS is folded into GAMMA_READ_ONLY_MODEL_VIEWS, so read
    # stays available while write is escalated to Admin-only.
    assert "SemanticLayer" in SupersetSecurityManager.GAMMA_READ_ONLY_MODEL_VIEWS


def test_semantic_view_view_menu_is_gamma_read_only() -> None:
    """Regression test (SWARM-SUP-PRIVESC-01): 'SemanticView' must be in
    GAMMA_READ_ONLY_MODEL_VIEWS.

    A SemanticView is a datasource-equivalent explorable (like Dataset): Gamma
    may read it (required by DatasourceRestApi.combined_list) but must not write
    it. Omitting it silently grants Gamma write access.
    """
    assert "SemanticView" in SupersetSecurityManager.GAMMA_READ_ONLY_MODEL_VIEWS


def test_gamma_cannot_write_semantic_layer(app_context: None) -> None:
    """Gamma/Alpha must not receive write on the SemanticLayer data connection."""
    from superset.extensions import appbuilder

    sm = SupersetSecurityManager(appbuilder)
    pvm = MagicMock()
    pvm.permission.name = "can_write"
    pvm.view_menu.name = "SemanticLayer"

    assert sm._is_admin_only(pvm) is True
    assert sm._is_gamma_pvm(pvm) is False


def test_gamma_cannot_write_semantic_view(app_context: None) -> None:
    """Gamma must not receive write on a SemanticView; write is Alpha-only."""
    from superset.extensions import appbuilder

    sm = SupersetSecurityManager(appbuilder)
    pvm = MagicMock()
    pvm.permission.name = "can_write"
    pvm.view_menu.name = "SemanticView"

    assert sm._is_alpha_only(pvm) is True
    assert sm._is_gamma_pvm(pvm) is False


def test_gamma_can_read_semantic_view(app_context: None) -> None:
    """Gamma retains read on SemanticView (needed for the combined datasource list)."""
    from superset.extensions import appbuilder

    sm = SupersetSecurityManager(appbuilder)
    pvm = MagicMock()
    pvm.permission.name = "can_read"
    pvm.view_menu.name = "SemanticView"

    assert sm._is_alpha_only(pvm) is False
    assert sm._is_gamma_pvm(pvm) is True


def test_is_gamma_pvm_allows_copy_clipboard(app_context: None) -> None:
    """Verify _is_gamma_pvm returns True for can_copy_clipboard."""
    from superset.extensions import appbuilder

    sm = SupersetSecurityManager(appbuilder)
    pvm = MagicMock()
    pvm.permission.name = "can_copy_clipboard"
    pvm.view_menu.name = "Superset"
    # Ensure the pvm doesn't trigger other exclusion checks
    with (
        patch.object(sm, "_is_user_defined_permission", return_value=False),
        patch.object(sm, "_is_admin_only", return_value=False),
        patch.object(sm, "_is_alpha_only", return_value=False),
        patch.object(sm, "_is_sql_lab_only", return_value=False),
        patch.object(sm, "_is_accessible_to_all", return_value=False),
    ):
        assert sm._is_gamma_pvm(pvm) is True
