from pathlib import Path

__version__ = '0.9.0'

_extern_js = Path(__file__).with_name('pgweb.js').read_text()
