"""Conservative URL inspection. Fetches public HTTP(S) pages only."""
from __future__ import annotations
import ipaddress
from urllib.parse import urlparse

class URLAnalysisError(ValueError): pass

def _validate_public_host(host: str) -> None:
    if not host: raise URLAnalysisError('URL must include a hostname.')
    if host.lower() in {'localhost'} or host.endswith(('.local','.internal')):
        raise URLAnalysisError('Local and internal hostnames are blocked.')
    try:
        address=ipaddress.ip_address(host)
    except ValueError:
        # Hostnames are only inspected as text in this offline-first build; no DNS lookup or HTTP request is made.
        return
    if not address.is_global:
        raise URLAnalysisError('Private, loopback, link-local, and reserved network addresses are blocked.')

def inspect_url(url: str, *, fetch: bool = True, timeout: int = 8) -> dict:
    raw=(url or '').strip()
    if len(raw)>2048: raise URLAnalysisError('URL is too long.')
    if '://' not in raw: raw='https://'+raw
    parsed=urlparse(raw)
    if parsed.scheme not in {'http','https'}: raise URLAnalysisError('Only HTTP and HTTPS URLs are supported.')
    if parsed.username or parsed.password: raise URLAnalysisError('URLs containing embedded credentials are blocked.')
    _validate_public_host(parsed.hostname or '')
    flags=[]
    if parsed.scheme=='http': flags.append('The URL uses unencrypted HTTP.')
    host=(parsed.hostname or '').lower()
    if host.startswith('xn--') or '.xn--' in host: flags.append('Internationalized/punycode domain: check for look-alike characters.')
    if len(host.split('.'))>=5: flags.append('Unusually deep subdomain structure.')
    if any(x in host for x in ('login','verify','secure','account','payment')): flags.append('Domain contains a sensitive-action keyword; this alone does not prove phishing.')
    result={'url':raw,'hostname':host,'reachable':False,'status_code':None,'title':'','description':'','flags':flags,'notes':['This is a preliminary URL check, not a reputation or malware verdict. Redirects are not followed.']}
    if fetch:
        result['notes'].append('Live page retrieval is intentionally disabled in this build to avoid server-side request forgery and DNS-rebinding risks. The URL/domain checks above are static indicators only.')
    return result
