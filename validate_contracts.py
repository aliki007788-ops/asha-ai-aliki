#!/usr/bin/env python3
"""Validate ASHA Draft 2020-12 contracts, examples, and candidate model registry."""
from pathlib import Path
import json
from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource
ROOT=Path(__file__).resolve().parent
CON=ROOT/'contracts'; MODELS=ROOT/'models'
def read(p): return json.loads(p.read_text(encoding='utf-8'))
schemas={p.name:read(p) for p in CON.glob('*.schema.json')}
resources=[(d['$id'],Resource.from_contents(d)) for d in schemas.values()]
registry=Registry().with_resources(resources)
for name,doc in schemas.items(): Draft202012Validator.check_schema(doc)
common=schemas['common.schema.json']['$defs']
req_env=Draft202012Validator(common['OperationRequestEnvelope'],registry=registry,format_checker=FormatChecker())
res_env=Draft202012Validator(common['OperationResponseEnvelope'],registry=registry,format_checker=FormatChecker())
model_schema=read(MODELS/'registry.schema.json'); model_registry=read(MODELS/'registry.json')
Draft202012Validator.check_schema(model_schema)
Draft202012Validator(model_schema,format_checker=FormatChecker()).validate(model_registry)
errors=[]; total_payloads=0; total_envelopes=0
for p in sorted((CON/'examples').glob('EX-*.json')):
    ex=read(p); contract=ex['contract']+'.schema.json'; root_schema=schemas[contract]
    for key,validator in [('request_envelope',req_env),('expected_response_envelope',res_env)]:
        try: validator.validate(ex[key]); total_envelopes+=1
        except Exception as e: errors.append((p.name+':'+key,type(e).__name__+': '+str(e).splitlines()[0]))
    for key,refkey in [('request_payload','request_schema_ref'),('expected_response_payload','expected_schema_ref')]:
        ref=ex.get(refkey,'')
        if '#/$defs/' not in ref: continue
        defname=ref.split('#/$defs/',1)[1]
        if defname not in root_schema.get('$defs',{}):
            errors.append((p.name+':'+key,'Unknown $defs reference: '+defname)); continue
        validator=Draft202012Validator(root_schema['$defs'][defname],registry=registry,format_checker=FormatChecker())
        valid=not bool(list(validator.iter_errors(ex[key])))
        should_be_valid=ex.get('request_schema_expected_valid',True) if key=='request_payload' else True
        if valid != should_be_valid:
            msg='payload should have been rejected' if not should_be_valid else 'payload failed schema validation'
            errors.append((p.name+':'+key,msg))
        total_payloads+=1
if errors:
    for name,e in errors: print(name,e)
    raise SystemExit(1)
print(f'OK: {len(schemas)} JSON Schema files checked; model registry valid; {len(list((CON/"examples").glob("EX-*.json")))} examples; {total_envelopes} envelopes and {total_payloads} payload checks passed (including expected negative fixtures).')
