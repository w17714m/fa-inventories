"""Sphinx configuration for proyecto-uv documentation."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / 'src'
sys.path.insert(0, str(SRC))

project = 'proyecto-uv'
copyright = '2026, proyecto-uv'
author = 'proyecto-uv'
release = '0.1.0'

extensions = [
    'sphinx.ext.autodoc',
    'sphinx.ext.viewcode',
]

templates_path = ['_templates']
exclude_patterns = []
language = 'es'

autodoc_default_options = {
    'members': True,
    'member-order': 'bysource',
    'undoc-members': False,
    'private-members': True,
    'show-inheritance': True,
    'imported-members': False,
    'inherited-members': False,
    'exclude-members': (
        'model_config,model_fields,model_computed_fields,'
        'model_extra,model_private_attributes,metadata,registry'
    ),
}
autodoc_typehints = 'description'
autodoc_inherit_docstrings = False
suppress_warnings = ['ref.python', 'ref.ref', 'ref.doc']

html_theme = 'alabaster'
html_static_path = ['_static']


def setup(app):
    """Skip Pydantic v2 mock descriptors that break autodoc introspection."""

    def skip_pydantic_mocks(app, what, name, obj, skip, options):
        try:
            getattr(obj, '__doc__', None)
        except Exception:
            return True
        return skip

    app.connect('autodoc-skip-member', skip_pydantic_mocks)
