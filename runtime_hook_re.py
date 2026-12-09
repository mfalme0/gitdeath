# Runtime hook to fix re._casefix import issue in Python 3.14+
# This module provides the _casefix functionality that Python 3.14's re module expects

import sys

# Create a fake _casefix module with all attributes Python 3.14's re module expects
class _CaseFixModule:
    """Fake _casefix module for Python 3.14+ compatibility"""
    
    # Python 3.14's re._compiler expects these attributes
    _EXTRA_CASES = {}
    
    @staticmethod
    def _casefix(ch, flags):
        """Case fixing function for regex compilation"""
        if flags & 2:  # re.IGNORECASE
            return ch.lower()
        return ch

# Install the fake module
casefix_module = _CaseFixModule()
sys.modules['re._casefix'] = casefix_module

# Also install _re module
_re_module = type(sys)('_re')
_re_module._casefix = casefix_module
_re_module._EXTRA_CASES = {}
sys.modules['_re'] = _re_module

# Also patch the re module directly
import re
if not hasattr(re, '_casefix'):
    re._casefix = casefix_module
if not hasattr(re, '_EXTRA_CASES'):
    re._EXTRA_CASES = {}