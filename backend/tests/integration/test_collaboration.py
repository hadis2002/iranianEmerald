import json

import pytest

from app.config import settings
from app.database import SessionLocal
from app.models import CollaborationArtifact, CollaborationJob
from app.services.collaboration import Generated, numeric_tokens, validate_numbers
from tests.integration.test_negotiation import setup_room


@pytest.mark.parametrize('source,result', [('25 USD for 5 kg','26 USD for 5 kg'),('25 USD','25 IRR'),('25.50 USD','2550 USD')])
def test_translation_rejects_changed_values(source,result):
    with pytest.raises(ValueError): validate_numbers(source,result,exact=True)


def test_unicode_numbers_and_no_ai_agreement():
    assert numeric_tokens('۲۵ USD')==numeric_tokens('25 USD')
    with pytest.raises(ValueError):
        Generated.model_validate({'content':'accepted','language':'en','uncertain':False,
            'terms':[{'name':'price','value':'25 USD','state':'agreed'}]})


async def test_consent_durable_job_edit_and_revocation(client,monkeypatch):
    monkeypatch.setattr(settings,'ai_enabled',True)
    buyer,admin,_,room=await setup_room(client)
    url='/api/v1/negotiations/'+room['id']
    async def post(path,body,actor=buyer,status=200):
        response=await client.post(url+path,headers=actor,json=body)
        assert response.status_code==status,response.text
        return response.json()
    await post('/jobs',{'revision':0,'kind':'translation','source_text':'25 USD for 5 kg','language':'fa'},status=403)
    await post('/consent',{'revision':0,'processing':True,'recording':False})
    await post('/consent',{'revision':1,'processing':True,'recording':False},admin)
    queued=await post('/jobs',{'revision':2,'kind':'translation','source_text':'25 USD for 5 kg','language':'fa'})
    async with SessionLocal() as db:
        job=await db.get(CollaborationJob,queued['id'])
        source=await db.get(CollaborationArtifact,job.source_id)
        assert source.content=='25 USD for 5 kg' and job.status=='queued'
    # Exercise the durable worker against a deterministic local-provider adapter, not a claimed model benchmark.
    from app.collaboration import worker
    async def local_result(kind,source,language):
        return {'content':'25 USD برای 5 kg','language':'fa','uncertain':False,'terms':[]}
    monkeypatch.setattr(worker,'generate',local_result)
    claimed=await worker.claim(); assert claimed[0]==queued['id']
    await worker.process(*claimed)
    history=(await client.get(url+'/collaboration',headers=buyer)).json()
    assert history['jobs'][0]['status']=='succeeded'
    artifact=history['artifacts'][0]
    assert json.loads(artifact['content'])['content']=='25 USD برای 5 kg'
    state=(await client.get(url,headers=buyer)).json()
    edited=await post('/artifacts',{'revision':state['revision'],'source_id':artifact['id'],
        'content':'Human correction: 25 USD for 5 kg','language':'en'})
    assert edited['version']==2 and edited['source_id']==artifact['id']
    assert (await client.get(url+'/artifacts/'+artifact['id'],headers=buyer)).json()['content']==artifact['content']
    await post('/consent',{'revision':state['revision']+1,'processing':False,'recording':False},admin)
    await post('/jobs',{'revision':state['revision']+2,'kind':'summary','source_text':'25 USD for 5 kg','language':'auto'},status=403)
