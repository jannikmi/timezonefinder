# Configuration file for the Sphinx documentation builder.
#
# This file only contains a selection of the most common options. For a full
# list see the documentation:
# https://www.sphinx-doc.org/en/master/usage/configuration.html


# ATTENTION: all required packages must be configured to be installed during the online build!

# -- Path setup --------------------------------------------------------------

# If extensions (or modules to document with autodoc) are in another directory,
# add these directories to sys.path here. If the directory is relative to the
# documentation root, use os.path.abspath to make it absolute, like shown here.

import os
import sys
import tomllib

# Get the project root dir, which is the parent dir of this

cwd = os.getcwd()
project_root = os.path.dirname(cwd)

# Insert the project root dir as the first element in the PYTHONPATH.
# This ensures that the source package is importable
sys.path.insert(0, os.path.join(project_root))
# ... and the data distribution alongside it, since `timezonefinder.configs` imports
# `timezonefinder_data` to locate the boundary data. Read the Docs
# installs docs/requirements_docs.txt and never the project itself, so both packages
# are reached from the checkout - which is also what keeps the docs building before
# the data distribution has been published to PyPI at all.
sys.path.insert(0, os.path.join(project_root, "packages", "timezonefinder-data"))

# needed for auto document, ATTENTION: must then be installed during online build!
import timezonefinder  # noqa: E402, F401 Module level import not at top of file

# -- Project information -----------------------------------------------------

project = "timezonefinder"
copyright = "2016, Jannik Kissinger"
author = "Jannik Kissinger"

# The full version, including alpha/beta/rc tags.
# Read from the file rather than from `uv version`: requirements_docs.txt installs no `uv`,
# and a shell call puts whatever the command prints, an error included, into page titles.
with open(os.path.join(project_root, "pyproject.toml"), "rb") as pyproject_file:
    release = tomllib.load(pyproject_file)["project"]["version"]

# -- General configuration ---------------------------------------------------

# Add any Sphinx extension module names here, as strings. They can be
# extensions coming with Sphinx (named 'sphinx.ext.*') or your custom
# ones.
extensions = [
    "sphinx.ext.autodoc",  # automatically document with docstring
    "sphinx.ext.viewcode",
    "myst_parser",  # CHANGELOG.md, included by 6_changelog.rst
    "sphinx_copybutton",  # a copy button on every code block
    # 'sphinx.ext.intersphinx', # to auto  link to other online documentations
]

# Copy an interactive example without its prompts and output. Blocks without a prompt are
# copied whole.
copybutton_prompt_text = r">>> |\.\.\. "
copybutton_prompt_is_regexp = True

autodoc_default_options = {
    "members": "__all__",
    "member-order": "bysource",
    "special-members": "__init__",
    "undoc-members": True,
    "exclude-members": "__weakref__",
    "show-inheritance": True,
    "inherited-members": True,
}

# Add any paths that contain templates here, relative to this directory.
templates_path = ["_templates"]

# The suffix of source filenames.
source_suffix = {".rst": "restructuredtext"}

# The master toctree document.
master_doc = "index"

# List of patterns, relative to source directory, that match files and
# directories to ignore when looking for source files.
# This pattern also affects html_static_path and html_extra_path.
exclude_patterns = ["_build", "Thumbs.db", ".DS_Store"]

# The reST default role (used for this markup: `text`) to use for all
# documents.
# default_role = None

# If true, '()' will be appended to :func: etc. cross-reference text.
# add_function_parentheses = True

# If true, the current module name will be prepended to all description
# unit titles (such as .. function::).
# add_module_names = False

# If true, sectionauthor and moduleauthor directives will be shown in the
# output. They are ignored by default.
# show_authors = False

# A list of ignored prefixes for module index sorting.
# modindex_common_prefix = ["multivar_horner."]

# If true, keep warnings as "system message" paragraphs in the built
# documents.
# keep_warnings = False

# -- Options for HTML output -------------------------------------------------

html_theme = "furo"
html_static_path = ["_static"]
html_css_files = ["custom.css"]
html_title = f"timezonefinder {release}"

# Read the Docs sets this per version; it makes every page name its canonical URL, so that
# search engines do not rank an old version of a page above the current one.
html_baseurl = os.environ.get("READTHEDOCS_CANONICAL_URL", "")

html_theme_options = {
    # "view source" and "edit this page" links on every page
    "source_repository": "https://github.com/jannikmi/timezonefinder/",
    "source_branch": "master",
    "source_directory": "docs/",
    # the accent of the banner, lightened for contrast on the dark background
    "light_css_variables": {
        "color-brand-primary": "#4338ca",
        "color-brand-content": "#4338ca",
    },
    "dark_css_variables": {
        "color-brand-primary": "#a5b4fc",
        "color-brand-content": "#a5b4fc",
    },
}
