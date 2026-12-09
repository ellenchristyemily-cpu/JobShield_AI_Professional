"""Combines existing ML/rule engines with extracted text and transparent caveats."""
from modules.scam_detector import detect_scam

def analyze_text(text: str) -> dict:
    if not isinstance(text,str) or len(text.strip())<20:
        raise ValueError('At least 20 characters of readable job content are required.')
    score,risk,reasons=detect_scam(text)
    result={'rule_score':score,'risk':risk,'reasons':reasons,'ml_result':None,'fake_probability':None,'ml_available':False}
    try:
        from modules.ml_detector import predict_job
        label,prob=predict_job(text)
        result.update({'ml_result':label,'fake_probability':prob,'ml_available':True})
    except Exception as exc:
        result['ml_note']=f'ML prediction unavailable: {exc}'
    if not reasons: result['reasons']=['No configured keyword indicators were found; this does not establish that the job is genuine.']
    result['recommendation']='Verify the employer using contact details independently obtained from its official website. Never share OTPs or pay recruitment fees.'
    return result
