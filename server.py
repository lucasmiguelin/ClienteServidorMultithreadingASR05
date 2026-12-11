import argparse, time
from socket    import *
from threading import Thread
from constCS   import * #-

def processa(comando):
  partes = comando.split()          # ex.: "add 2 3" -> ["add", "2", "3"]
  op, args = partes[0], partes[1:]
  try:
    if op == 'add':     return str(float(args[0]) + float(args[1]))
    if op == 'sub':     return str(float(args[0]) - float(args[1]))
    if op == 'mul':     return str(float(args[0]) * float(args[1]))
    if op == 'div':     return str(float(args[0]) / float(args[1]))
    if op == 'upper':   return ' '.join(args).upper()
    if op == 'reverse': return ' '.join(args)[::-1]
    return 'operacao desconhecida'
  except ZeroDivisionError:
    return 'erro: divisao por zero'
  except (IndexError, ValueError):
    return 'erro: argumentos invalidos'

def atende(conn):                   # trata UMA requisicao (varias operacoes separadas por ';')
  data = conn.recv(1024)
  if data:
    comandos = bytes.decode(data).split(';')
    resultados = [processa(c) for c in comandos if c.strip()]
    time.sleep(args.atraso)         # simula o custo do processamento (ex.: acesso a disco/BD)
    conn.send(str.encode(';'.join(resultados)))
  conn.close()

p = argparse.ArgumentParser()
p.add_argument('--porta',  type=int,   default=PORT)
p.add_argument('--atraso', type=float, default=0.01, help='segundos de processamento simulado por requisicao')
p.add_argument('--single', action='store_true',      help='versao single-threaded (tarefa anterior)')
args = p.parse_args()

s = socket(AF_INET, SOCK_STREAM)
s.setsockopt(SOL_SOCKET, SO_REUSEADDR, 1)
s.bind((HOST, args.porta))
s.listen(1024)
print('Servidor', 'single-threaded' if args.single else 'multithread', 'em', HOST, args.porta)
while True:
  conn, addr = s.accept()
  if args.single:
    atende(conn)                                   # atende uma requisicao de cada vez
  else:
    Thread(target=atende, args=(conn,)).start()    # nova thread para cada requisicao
