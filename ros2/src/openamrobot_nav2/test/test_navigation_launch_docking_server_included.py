#!/usr/bin/env python3
"""Test navigation_launch includes the docking_server node (PSW #123)."""

from pathlib import Path


def test_docking_server_in_launch_file():
    """Docking server should be explicitly added to navigation_launch.py."""
    nav2_pkg = Path(__file__).parent.parent
    nav_launch = nav2_pkg / 'launch' / 'navigation_launch.py'

    content = nav_launch.read_text()
    assert 'docking_server' in content, 'docking_server not in navigation_launch.py'
    assert 'opennav_docking' in content, 'opennav_docking package not referenced'


def test_docking_server_in_lifecycle_nodes():
    """Docking server should be in the lifecycle_nodes list."""
    nav2_pkg = Path(__file__).parent.parent
    nav_launch = nav2_pkg / 'launch' / 'navigation_launch.py'

    content = nav_launch.read_text()
    # Check that docking_server is added to lifecycle_nodes
    assert "'docking_server'" in content, 'docking_server not in lifecycle_nodes'


def test_docking_server_configured_in_params():
    """Docking server should be configured in nav2_params.yaml."""
    nav2_pkg = Path(__file__).parent.parent
    nav_params = nav2_pkg / 'config' / 'nav2_params.yaml'

    content = nav_params.read_text()
    assert 'docking_server:' in content, 'docking_server config not in nav2_params.yaml'


if __name__ == '__main__':
    import pytest
    pytest.main([__file__, '-v'])
