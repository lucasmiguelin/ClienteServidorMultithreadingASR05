import argparse, random, time
from socket    import *
from threading import Thread
from constCS   import * #-

OPS      = ['add', 'sub', 'mul', 'div', 'upper', 'reverse']
PALAVRAS = ['ola', 'mundo', 'socket', 'thread', 'cliente', 'servidor']

def gera_requisicao():              # ex.: "add 37 5;upper socket;div 8 0"
  comandos = []
  for _ in range(random.randint(1, 3)):
    op = random.choice(OPS)
    if op in ('upper', 'reverse'):
      comandos.append(op + ' ' + random.choice(PALAVRAS))
    else:
      comandos.append('%s %d %d' % (op, random.randint(0, 100), random.randint(0, 100)))
  return ';'.join(comandos)

def envia(servidor, requisicao, respostas, i):
  try:
    s = socket(AF_INET, SOCK_STREAM)
    s.connect(servidor)
    s.send(str.encode(requisicao))
    respostas[i] = bytes.decode(s.recv(1024))
    s.close()
  except OSError:
    respostas[i] = None             # falha contabilizada no final

p = argparse.ArgumentParser()
p.add_argument('n', type=int, nargs='?', default=1000, help='quantidade de requisicoes')
p.add_argument('--single', action='store_true', help='envia uma requisicao de cada vez (sem threads)')
p.add_argument('--servidores', nargs='+', default=['%s:%d' % (HOST, PORT)], help='lista host:porta')
args = p.parse_args()

servidores = [(h, int(pt)) for h, pt in (x.split(':') for x in args.servidores)]
random.seed(42)                     # mesmas requisicoes em todos os experimentos
requisicoes = [gera_requisicao() for _ in range(args.n)]
respostas   = [None] * args.n

inicio = time.perf_counter()
if args.single:
  for i, req in enumerate(requisicoes):
    envia(servidores[i % len(servidores)], req, respostas, i)
else:
  threads = [Thread(target=envia, args=(servidores[i % len(servidores)], req, respostas, i))
             for i, req in enumerate(requisicoes)]   # uma thread por requisicao
  for t in threads: t.start()
  for t in threads: t.join()
tempo = time.perf_counter() - inicio

for req, resp in list(zip(requisicoes, respostas))[:3]:
  print(req, '=>', resp)
ok = sum(r is not None for r in respostas)
print('cliente=%s servidores=%d requisicoes=%d ok=%d tempo=%.3fs vazao=%.0f req/s'
      % ('single' if args.single else 'multithread', len(servidores), args.n, ok, tempo, args.n / tempo))
