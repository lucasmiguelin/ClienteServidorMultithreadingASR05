# Cliente-Servidor Multithread (ASR 05)

Evolução da tarefa ASR 04 (servidor de operações remotas). O cliente envia requisições com uma ou mais
operações separadas por `;` (ex.: `add 3 94;upper socket`), o servidor processa e devolve os resultados.

Nesta versão:

- o **servidor** dispara uma nova thread para cada requisição recebida;
- o **cliente** envia cada requisição por uma nova thread, em paralelo, para um ou mais servidores;
- as requisições são **geradas automaticamente** com números e palavras aleatórios (semente fixa, para que
  todos os experimentos usem as mesmas requisições);
- as duas versões anteriores continuam disponíveis com a opção `--single`, para comparar o desempenho.

## Operações

`add`, `sub`, `mul`, `div` (dois números) e `upper`, `reverse` (texto).

## Como executar

Ajuste o `HOST` em `constCS.py` (use `127.0.0.1` para testar numa máquina só).

```bash
# servidor
python3 server.py                     # multithread (uma thread por requisição)
python3 server.py --single            # single-threaded (tarefa anterior)
python3 server.py --porta 5679        # outra porta, para ter um segundo servidor
python3 server.py --atraso 0          # sem processamento simulado (padrão: 0.01 s)

# cliente
python3 client.py 2000                # 2000 requisições, uma thread por requisição
python3 client.py 2000 --single       # 2000 requisições, uma de cada vez
python3 client.py 2000 --servidores 127.0.0.1:5678 127.0.0.1:5679   # distribui entre 2 servidores
```

O cliente mostra três requisições de exemplo com as respostas e, no fim, o tempo total e a vazão:

```
add 3 94;mul 31 28;sub 94 13 => 97.0;868.0;81.0
reverse cliente;add 75 54;add 3 11 => etneilc;129.0;14.0
sub 64 77 => -13.0
cliente=multithread servidores=1 requisicoes=2000 ok=2000 tempo=0.497s vazao=4021 req/s
```

## Experimento

Tempo para enviar, processar e receber a resposta de **2000 requisições**, com média de 3 execuções.
Medido em localhost, numa máquina Linux com 2 núcleos e Python 3.13.

O processamento real das operações leva microssegundos. Por isso o servidor simula um custo de processamento
com `--atraso`, como se cada requisição consultasse um disco ou banco de dados. O experimento foi feito com
10 ms (padrão) e sem atraso.

| Configuração                                        | Atraso 10 ms         | Sem atraso          |
|-----------------------------------------------------|----------------------|---------------------|
| A. Cliente single + servidor single (ASR 04)        | 20,950 s (95 req/s)  | 0,272 s (7344 req/s) |
| B. Cliente single + servidor multithread (original) | 21,232 s (94 req/s)  | 0,463 s (4323 req/s) |
| C. Cliente multithread + servidor multithread       | 0,497 s (4021 req/s) | 0,410 s (4878 req/s) |
| D. Cliente multithread + 2 servidores multithread   | 0,451 s (4431 req/s) | 0,446 s (4488 req/s) |

**Conclusões**

- Com 10 ms de processamento, a versão totalmente multithread (C) foi cerca de **42 vezes mais rápida** que
  a single-threaded (A). As 2000 esperas acontecem ao mesmo tempo em vez de uma depois da outra.
- Ter threads só no servidor (B) não ajudou: o cliente manda uma requisição e espera a resposta antes de
  mandar a próxima, então o servidor nunca recebe duas requisições ao mesmo tempo. O tempo fica igual ao de A
  (≈ 2000 × 10,5 ms), com o pequeno custo extra de criar uma thread por requisição.
- Sem atraso, a versão single-threaded foi a mais rápida. Como as operações são instantâneas, o custo de
  criar milhares de threads supera o ganho. Além disso, o GIL do Python impede que threads executem código
  Python em paralelo. Threads compensam quando as requisições passam tempo **esperando** (rede, disco, banco).
- Dividir as requisições entre 2 servidores (D) deu pouco ganho porque, na mesma máquina, o gargalo é o
  cliente criando as threads e as conexões. Com servidores em máquinas diferentes, a diferença deve ser maior.
