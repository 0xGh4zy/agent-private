#!/usr/bin/env python3
"""
يطبق على جذر الريبو (شغّله من /workspaces/AgntX-Hunter):
  python3 apply_fixes.py

1) يشيل الداشبورد القديم المحمي بالتوكن (framework/dashboard.py's serve()+_announce(),
   أمر `cli.py dashboard`، وملفات framework/static/* القديمة).
2) يحدّث 3 ملفات توثيق كانت بتشاور على الداشبورد القديم كبديل موثّق.
3) يسطّح 3 فولدرات بلايبوك متداخلة بالغلط (X/X/SKILL.md -> X/SKILL.md)
   ويحدّث مسارها في playbook_index.json.
4) يعيد توليد PUBLIC_FILE_SHA256_MANIFEST.json (قسمي files وglobal_files)
   بحيث يحذف/يسمي/يحدّث hash الملفات المتأثرة بس، من غير ما يلمس الباقي.

لا يعمل git add/commit ولا يبني زيب. دول خطوات منفصلة بعده.
"""
import hashlib
import io
import json
from pathlib import Path

ROOT = Path('.').resolve()


def write(path, text):
    p = ROOT / path
    p.write_text(text, encoding='utf-8', newline='')
    print(f"كتبت: {path}")


def check_unique_replace(path, old, new, label=None):
    p = ROOT / path
    s = p.read_text(encoding='utf-8')
    n = s.count(old)
    if n != 1:
        raise SystemExit(f"فشل: '{label or path}' — متوقع تطابق واحد بس، لقيت {n}")
    s = s.replace(old, new)
    p.write_text(s, encoding='utf-8')
    print(f"عدّلت: {path}" + (f" ({label})" if label else ""))


# ========== 1) dashboard.py: شيل serve() و_announce()، سيب الهيلبرز بس ==========
DASHBOARD_NEW = '''"""Shared evidence/verification helpers used by the CLI and the Unified dashboard.

The framework's own standalone authenticated dashboard server has been retired;
local review now happens exclusively through the Unified tokenless dashboard
(`python -m pentest.unified.server`). These two functions remain because they
are still imported by `report.py` and `pentest/unified/adapter.py`.
"""
import json
import re
import hashlib
from pathlib import Path
from .probe import require_unauthenticated_receipt
from .catalog import family_for


def _sealed_evidence(db, output_root, evidence_id, engagement_id):
    """Read only the recorded, intact artifact inside this dashboard's root."""
    if not evidence_id:return None
    row=db.execute('SELECT engagement_id,relative_path,sha256 FROM evidence WHERE id=?',(evidence_id,)).fetchone()
    if not row or row['engagement_id']!=engagement_id:return None
    try:
        root=Path(output_root).resolve()
        dest=(root/row['relative_path']).resolve()
        if not dest.is_relative_to(root) or not dest.is_file():return None
        raw=dest.read_bytes()
        if hashlib.sha256(raw).hexdigest()!=row['sha256']:return None
        sealed=json.loads(raw)
        return sealed if isinstance(sealed,dict) else None
    except (OSError,ValueError,TypeError,RecursionError):return None


def _verification_state(db, output_root, record, verifications):
    """Human decisions and queue/status labels never supply missing proof."""
    state={'validator':None,'verification_tier':None,
           'independently_verified':False,'replay_stable':False}
    if not verifications or verifications[-1]['verdict']!='confirmed':return state
    run=verifications[-1]
    if not run['evidence_id'] or run['evidence_id']==record['evidence_id']:return state
    sealed=_sealed_evidence(db,output_root,run['evidence_id'],record['engagement_id'])
    original=_sealed_evidence(db,output_root,record['evidence_id'],record['engagement_id'])
    if not sealed or not original:return state
    if (sealed.get('verdict')!='confirmed' or original.get('verdict')!='confirmed'
        or sealed.get('target')!=record['target'] or original.get('target')!=record['target']):return state
    # Submission accepts catalog aliases but stores the finding's canonical
    # family. An otherwise valid sealed "idor" record still belongs to access-auth.
    if any(not isinstance(item.get('family'),str) or family_for(item['family'])!=record['family']
           for item in (sealed,original)):return state
    # These identities are recorded by the independent submission gateway, not
    # inferred from a finding's lifecycle status or a worker's exit status.
    operator=sealed.get('independent_operator')
    if any(not isinstance(item.get(key),str) or not item[key].strip()
           for item in (sealed,original) for key in ('performed_by','execution_id')):return state
    if (operator!=sealed['performed_by'] or operator==original['performed_by']
        or sealed['execution_id']==original['execution_id']):return state
    proof=sealed.get('gateway_verified_impact')
    if not isinstance(proof,dict) or proof.get('target')!=record['target']:return state
    validator=proof.get('validator')
    if validator=='public_protected_test_canary_v1' and record['family'] in ('access-auth','infra'):
        expected=proof.get('test_canary_sha256')
        observed=proof.get('observed_response')
        control=proof.get('control_response')
        if (not isinstance(expected,str) or not re.fullmatch(r'[0-9a-f]{64}',expected)
            or not isinstance(observed,dict) or not isinstance(control,dict)
            or not isinstance(proof.get('control_url'),str) or not proof['control_url']
            or proof['control_url']==record['target'] or observed.get('response_truncated')
            or observed.get('status_code')!=200 or observed.get('body_sha256')!=expected
            or control.get('status_code') not in (401,403,404) or control.get('body_sha256')==expected
            or not isinstance(control.get('body_sha256'),str)
            or not re.fullmatch(r'[0-9a-f]{64}',control['body_sha256'])):return state
        try:
            require_unauthenticated_receipt(observed,record['target'])
            require_unauthenticated_receipt(control,proof['control_url'])
        except ValueError:return state
        state.update(validator=validator,verification_tier='owned_canary',independently_verified=True)
    elif validator=='independent_replay_v1' and proof.get('reproduced') is True:
        first=proof.get('specialist_signature')
        second=proof.get('independent_signature')
        if (not isinstance(first,dict) or not isinstance(second,dict) or first!=second
            or type(first.get('status_code')) is not int
            or not isinstance(first.get('body_sha256'),str)
            or not re.fullmatch(r'[0-9a-f]{64}',first['body_sha256'])):return state
        state.update(validator=validator,verification_tier='independent_replay',replay_stable=True)
    return state
'''
write('pentest/framework/dashboard.py', DASHBOARD_NEW)

# ========== 2) cli.py: شيل أمر dashboard وحدّث رسالة review ==========
check_unique_replace(
    'pentest/framework/cli.py',
    "    s=sub.add_parser('knowledge');s.add_argument('--family',choices=sorted(FAMILIES))\n"
    "    s=sub.add_parser('dashboard');s.add_argument('--port',type=int,default=5076)\n"
    "    opts=p.parse_args(argv)",
    "    s=sub.add_parser('knowledge');s.add_argument('--family',choices=sorted(FAMILIES))\n"
    "    opts=p.parse_args(argv)",
    "إزالة subparser الداشبورد",
)
check_unique_replace(
    'pentest/framework/cli.py',
    "        if opts.cmd=='dashboard':\n"
    "            from .dashboard import serve\n"
    "            serve(opts.db,opts.port,opts.output)\n"
    "            return 0\n"
    "        if opts.cmd=='review':\n"
    "            # Specialist subprocesses share this CLI and must not be able to\n"
    "            # approve their own output via the generic write gateway.\n"
    "            raise ValueError('Manual approval is dashboard-only. Open the local dashboard and review evidence interactively.')",
    "        if opts.cmd=='review':\n"
    "            # Specialist subprocesses share this CLI and must not be able to\n"
    "            # approve their own output via the generic write gateway.\n"
    "            raise ValueError('Manual approval is dashboard-only. Start the Unified dashboard with `python -m pentest.unified.server` and review evidence interactively.')",
    "إزالة استدعاء serve() وتحديث الرسالة",
)

# ========== 3) حذف الواجهة القديمة ==========
for f in ('app.css', 'app.js', 'index.html'):
    p = ROOT / 'pentest/framework/static' / f
    if p.exists():
        p.unlink()
        print(f"حذفت: pentest/framework/static/{f}")
static_dir = ROOT / 'pentest/framework/static'
if static_dir.exists() and not any(static_dir.iterdir()):
    static_dir.rmdir()
    print("حذفت الفولدر: pentest/framework/static")

# ========== 4) توثيق: LOCAL_TOKENLESS_REVIEW.md ==========
check_unique_replace(
    'LOCAL_TOKENLESS_REVIEW.md',
    "prompt or verifier is launched when a review is saved. Legacy records remain\n"
    "read-only. The separate framework dashboard still supports its authenticated\n"
    "reviewer-token workflow.",
    "prompt or verifier is launched when a review is saved. Legacy records remain\n"
    "read-only. The framework's separate token-protected dashboard server and its\n"
    "`python -m pentest.framework.cli dashboard` command have been retired; the\n"
    "Unified dashboard is the only local review path.",
)

# ========== 5) توثيق: README_PUBLIC_RELEASE.md ==========
check_unique_replace(
    'README_PUBLIC_RELEASE.md',
    "still apply. This single-user mode does not authenticate local processes; keep\n"
    "it bound to localhost. CLI `review` cannot approve findings. The alternative\n"
    "framework dashboard retains its separate authenticated workflow.",
    "still apply. This single-user mode does not authenticate local processes; keep\n"
    "it bound to localhost. CLI `review` cannot approve findings. The framework's\n"
    "separate token-protected dashboard has been retired; the Unified dashboard is\n"
    "the only local review path.",
)

# ========== 6) offsec-v4-operator.md: استبدال أمر التشغيل ==========
check_unique_replace(
    '.opencode/agents/offsec-v4-operator.md',
    "py -3 -m pentest.framework.cli tasks --engagement YOUR_AUTHORIZED_ENGAGEMENT\n"
    "py -3 -m pentest.framework.cli dashboard\n"
    "```",
    "py -3 -m pentest.framework.cli tasks --engagement YOUR_AUTHORIZED_ENGAGEMENT\n"
    "py -3 -m pentest.unified.server\n"
    "```",
)

# ========== 7) تسطيح الفولدرات المتداخلة ==========
NESTED = [
    'otp-bruteforce-testing',
    'stack-bounds-format-auditing',
    'url-parser-confusion-testing',
]
PLAYBOOKS = ROOT / 'pentest/intelligence_source/playbooks'
for name in NESTED:
    outer = PLAYBOOKS / name
    inner_file = outer / name / 'SKILL.md'
    target_file = outer / 'SKILL.md'
    if inner_file.exists():
        inner_file.rename(target_file)
        (outer / name).rmdir()
        print(f"سطّحت: {name}")
    elif target_file.exists():
        print(f"ملحوظة: {name} مسطّح بالفعل")
    else:
        raise SystemExit(f"فشل: ملف {name} مش موجود في أي من الموقعين")

# ========== 8) تحديث playbook_index.json ==========
IDX = ROOT / 'pentest/intelligence_source/playbook_index.json'
s = IDX.read_text(encoding='utf-8')
old_idx_path = ('intelligence_source/playbooks/otp-bruteforce-testing/'
                'otp-bruteforce-testing/SKILL.md')
new_idx_path = 'intelligence_source/playbooks/otp-bruteforce-testing/SKILL.md'
n = s.count(old_idx_path)
if n == 1:
    s = s.replace(old_idx_path, new_idx_path)
    IDX.write_text(s, encoding='utf-8')
    print("عدّلت: playbook_index.json (مسار otp-bruteforce-testing)")
elif n == 0 and new_idx_path in s:
    print("ملحوظة: مسار otp-bruteforce-testing في الفهرس مسطّح بالفعل")
else:
    raise SystemExit(f"فشل تحديث playbook_index.json: عدد التطابقات غير متوقع ({n})")

# ========== 9) إعادة توليد PUBLIC_FILE_SHA256_MANIFEST.json ==========
MANIFEST = ROOT / 'PUBLIC_FILE_SHA256_MANIFEST.json'
manifest = json.loads(MANIFEST.read_text(encoding='utf-8'))


def global_key(k):
    return k[len('.opencode/'):] if k.startswith('.opencode/') else k


removed_keys = [f'pentest/framework/static/{f}' for f in ('app.css', 'app.js', 'index.html')]
renamed_keys = {
    f'pentest/intelligence_source/playbooks/{name}/{name}/SKILL.md':
        f'pentest/intelligence_source/playbooks/{name}/SKILL.md'
    for name in NESTED
}
changed_content_keys = [
    '.opencode/agents/offsec-v4-operator.md',
    'LOCAL_TOKENLESS_REVIEW.md',
    'README_PUBLIC_RELEASE.md',
    'pentest/framework/cli.py',
    'pentest/framework/dashboard.py',
    'pentest/intelligence_source/playbook_index.json',
]

for section in ('files', 'global_files'):
    d = manifest[section]
    for old in removed_keys:
        k = global_key(old) if section == 'global_files' else old
        d.pop(k, None)
    for old, new in renamed_keys.items():
        k_old = global_key(old) if section == 'global_files' else old
        k_new = global_key(new) if section == 'global_files' else new
        if k_old in d:
            d[k_new] = d.pop(k_old)
    for name in changed_content_keys:
        k = global_key(name) if section == 'global_files' else name
        if k in d:
            d[k] = hashlib.sha256((ROOT / name).read_bytes()).hexdigest()

MANIFEST.write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8', newline='\r\n')
print("أعدت توليد: PUBLIC_FILE_SHA256_MANIFEST.json")

print("\nكل التعديلات اتطبقت. الخطوة الجاية: شغّل verify_and_package.sh")
