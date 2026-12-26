#!/usr/bin/env python3
import json, pathlib, sys, xml.etree.ElementTree as ET
from collections import Counter

def unique(pairs):
 d={}
 for k,v in pairs:
  if k in d: raise ValueError('duplicate key: '+k)
  d[k]=v
 return d

def check(path, mode):
 lines=[]; records=[]; invalid=blank=duplicate=0
 with pathlib.Path(path).open(encoding='utf-8',newline='') as stream:
  for number,line in enumerate(stream,1):
   lines.append(line)
   if not line.strip(): blank+=1; continue
   try:
    if not line.endswith('\n'): raise ValueError('unterminated physical line')
    obj=json.loads(line,object_pairs_hook=unique)
    if not isinstance(obj,dict): raise ValueError('not object')
    for key in ('@timestamp','message','logger_name','thread_name','level'):
     if not isinstance(obj.get(key),str) or not obj[key]: raise ValueError('missing '+key)
    records.append(obj)
   except (ValueError,TypeError) as e:
    invalid+=1; duplicate+=int('duplicate key:' in str(e)); print(f'{path}:{number}: {e}',file=sys.stderr)
 assert lines and invalid==0 and blank==0 and len(records)==len(lines), f'{path}: invalid JSON'
 app=sum('app_name' in r for r in records); env=sum('env' in r for r in records)
 both=sum(r.get('app_name')=='order-service' and type(r.get('app_name')) is str and r.get('env')=='production' and type(r.get('env')) is str for r in records)
 wrong_app=sum('app_name' in r and (type(r['app_name']) is not str or r['app_name']!='order-service') for r in records)
 wrong_env=sum('env' in r and (type(r['env']) is not str or r['env']!='production') for r in records)
 levels=Counter(r['level'] for r in records)
 exceptions=[r for r in records if r.get('message')=='JSON_EXCEPTION_PROBE: controlled exception occurred' and r.get('level')=='ERROR']
 assert len(exceptions)==1 and len([r for r in records if r.get('message')=='JSON_INFO_PROBE: normal request processed'])>=2
 st=exceptions[0].get('stack_trace'); assert isinstance(st,str) and 'java.lang.IllegalStateException' in st and 'LoggingDemoController.exception' in st and 'Caused by: java.lang.IllegalArgumentException: JSON_CAUSE_PROBE' in st
 assert all(levels[k]>0 for k in ('INFO','WARN','ERROR'))
 assert any('profile is active: "prod"' in r['message'] for r in records)
 if mode=='baseline': assert app==env==both==0
 else: assert app==env==both==len(records) and wrong_app==wrong_env==0
 return {'path':str(path),'physical_lines':len(lines),'valid':len(records),'invalid':invalid,'blank':blank,'duplicate':duplicate,'app_name':app,'env':env,'both_correct':both,'missing_app_name':len(records)-app,'missing_env':len(records)-env,'incorrect_app_name':wrong_app,'incorrect_env':wrong_env,'coverage_percent':100*both/len(records),'INFO':levels['INFO'],'WARN':levels['WARN'],'ERROR':levels['ERROR'],'exceptions':len(exceptions),'exception_metadata':sum(e.get('app_name')=='order-service' and e.get('env')=='production' for e in exceptions)},records

x=ET.parse('src/main/resources/logback-spring.xml').getroot(); apps=x.findall('appender'); assert len(apps)==2
for a in apps:
 e=a.find('encoder'); assert e is not None and e.get('class')=='net.logstash.logback.encoder.LogstashEncoder'; assert json.loads(e.findtext('customFields'),object_pairs_hook=unique)=={'app_name':'order-service','env':'production'}
root=pathlib.Path('docs/evidence'); modes=[('baseline-json.log','baseline'),('baseline-file.log','baseline'),('enriched-json.log','enriched'),('enriched-file.log','enriched')]
results={}; recs={}
for name,mode in modes: results[name],recs[name]=check(root/name,mode)
assert recs['baseline-json.log']==recs['baseline-file.log'] and recs['enriched-json.log']==recs['enriched-file.log']
event=next(line for line in (root/'enriched-json.log').read_text().splitlines() if json.loads(line)['message']=='JSON_EXCEPTION_PROBE: controlled exception occurred')
(root/'enriched-exception-event.json').write_text(event+'\n')
(root/'metadata-validation.json').write_text(json.dumps(results,indent=2)+'\n')
b=results['baseline-json.log']; e=results['enriched-json.log']; f=results['enriched-file.log']
summary=(f'Baseline JSON: {b["valid"]} valid, {b["invalid"]} invalid, coverage {b["coverage_percent"]:.0f}%\nEnriched console: {e["valid"]} valid / {e["physical_lines"]} physical lines; invalid={e["invalid"]}; blank={e["blank"]}; duplicate={e["duplicate"]}\napp_name present: {e["app_name"]}; missing: {e["missing_app_name"]}; incorrect: {e["incorrect_app_name"]}\nenv present: {e["env"]}; missing: {e["missing_env"]}; incorrect: {e["incorrect_env"]}\nMetadata coverage: {e["coverage_percent"]:.0f}%\nLevels INFO={e["INFO"]}, WARN={e["WARN"]}, ERROR={e["ERROR"]}\nException events: {e["exceptions"]}; with metadata: {e["exception_metadata"]}\nEnriched file: {f["valid"]} valid; metadata coverage {f["coverage_percent"]:.0f}%\nConsole and file events match: yes\n')
(root/'metadata-validation.txt').write_text(summary); print(summary,end='')
