import asyncio,tempfile,json,time
from pathlib import Path
import models
from server import Engine, Handler
from manager_ui import serve
from wyoming.event import async_read_event, async_write_event
from wyoming.tts import Synthesize
from wyoming.audio import AudioChunk
from urllib.request import urlopen,Request
from urllib.parse import urlencode

def factory(folder,meta):return Engine("f01",1,0,folder,meta)
async def run():
 with tempfile.TemporaryDirectory() as temp:
  d=Path(temp)
  m=models.Manager(factory,d)
  m.configure({})
  print('boot',m.active['version'],len(m.engine.voices))
  srv=serve(m,host='127.0.0.1',port=0,gateway='127.0.0.1')
  base='http://127.0.0.1:'+str(srv.server_address[1])+'/'
  assert srv.token in urlopen(base).read().decode()
  def action(action,rev,ok=True,older=False,repo=models.DEFAULT):
   form=dict(repo=repo,revision=rev,action=action,older='yes' if older else 'no')
   req=Request(base+'change',data=urlencode(form).encode(),headers={'X-Model-Token':srv.token})
   assert urlopen(req).status==202
   time.sleep(.15)
   for i in range(240):
    state=json.load(urlopen(base+'status'))
    if not state['busy']:break
    time.sleep(.5)
   print(action,rev,state['message'],flush=True)
   assert not state['busy'] and state['failed']!=ok
  async def handle(r,w):await Handler(m,r,w).run()
  async with await asyncio.start_server(handle,'127.0.0.1',0) as server:
   r,w=await asyncio.open_connection(*server.sockets[0].getsockname())
   async def speak():
    await async_write_event(Synthesize("Das ist eine kurze Hörprobe mit Home Assistant.").event(),w)
    assert (await async_read_event(r)).type=='audio-start'
    total=0
    while (event:=await async_read_event(r)).type!='audio-stop':
     assert event.type=='audio-chunk'
     total+=len(AudioChunk.from_event(event).audio)
    assert total>12000
    print('Wyoming PCM',total)
   await speak()
   action('check','main')
   action('apply','v0.4',False)
   action('apply','v0.4',True,True)
   assert m.active['version']=='0.4'
   await speak()
   action('reset','main')
   assert m.active['version']=='0.6'
   action('download','main')
   action('apply','missing-v404',False)
   action('apply','main',False,repo='SebastianBodza/Kartoffel-TinyVoca-Missing-404')
   await speak()
   w.close();await w.wait_closed()
   m2=models.Manager(factory,d)
   print('recovered',m2.active['version'])
   assert m2.active==m.active
  srv.shutdown()
if __name__ == "__main__":
 asyncio.run(run())
