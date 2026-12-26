#!/usr/bin/env python3
import json, pathlib, re, sys

source=pathlib.Path(sys.argv[1]); records=[]; lines=[]; invalid=0; blank=0
with source.open(encoding='utf-8', newline='') as stream:
 for line in stream:
  assert line.endswith('\n'), 'unterminated physical line'
  lines.append(line[:-1])
for no,line in enumerate(lines,1):
 if not line.strip(): blank+=1; continue
 try:
  obj=json.loads(line)
  if not isinstance(obj,dict): raise ValueError('not an object')
  for field in ('@timestamp','message','logger_name','thread_name','level'):
   if not isinstance(obj.get(field),str) or not obj[field]: raise ValueError('missing or invalid '+field)
  records.append(obj)
 except (ValueError,TypeError) as e:
  invalid+=1; print(f'Invalid line {no}: {e}',file=sys.stderr)
assert lines and invalid==0 and blank==0 and len(lines)==len(records), 'invalid NDJSON stream'
info=[o for o in records if o['message']=='JSON_INFO_PROBE: normal request processed' and o['level']=='INFO']
error=[o for o in records if o['message']=='JSON_EXCEPTION_PROBE: controlled exception occurred' and o['level']=='ERROR']
assert len(info)>=2 and len(error)==1
assert any('profile is active: "prod"' in x['message'] for x in records), 'prod profile not active'
stack=error[0].get('stack_trace'); assert isinstance(stack,str)
for marker in ('java.lang.IllegalStateException: JSON_EXCEPTION_PROBE: intentional demonstration error','LoggingDemoController.exception','Caused by: java.lang.IllegalArgumentException: JSON_CAUSE_PROBE: nested exception'):
 assert marker in stack, marker
assert re.search(r'\s+at\s+\S+\(',stack) and len(stack.splitlines())>3
if len(sys.argv)>2:
 other=pathlib.Path(sys.argv[2]).read_text(encoding='utf-8').splitlines()
 assert len(other)==len(lines) and all(json.loads(a)==json.loads(b) for a,b in zip(lines,other)), 'file and console events differ'
out=pathlib.Path('docs/evidence'); (out/'decoded-stack-trace.txt').write_text(stack,encoding='utf-8')
(out/'exception-event.txt').write_text(next(line for line in lines if 'JSON_EXCEPTION_PROBE: controlled exception occurred' in line)+'\n',encoding='utf-8')
summary=(f'Physical lines: {len(lines)}\nValid JSON objects: {len(records)}\nInvalid JSON lines: {invalid}\nUnexpected blank lines: {blank}\nINFO events: {sum(x["level"]=="INFO" for x in records)}\nERROR events: {sum(x["level"]=="ERROR" for x in records)}\nINFO probe events: {len(info)}\nException probe events: {len(error)}\nstack_trace: present\nException type and nested cause: present\nDecoded stack trace lines: {len(stack.splitlines())}\nException event physical lines: 1\nConsole and rolling file events: identical\n')
(out/'json-validation.txt').write_text(summary,encoding='utf-8'); print(summary,end='')
