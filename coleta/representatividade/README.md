# Representatividade regional: como refazer os dados

Não roda na coleta automática. Os brutos ficam em `raw/representatividade/`, fora do repositório. Requer `pandas` e `shapely`.

| Arquivo em `raw/representatividade/` | Origem |
|---|---|
| `votacao_candidato_munzona_AAAA_RS.csv` e `detalhe_votacao_munzona_AAAA_RS.csv`, de 2006 a 2026 | TSE, `https://cdn.tse.jus.br/estatistica/sead/odsele/`, pasta com o nome do arquivo, `_AAAA.zip`; extrair só o do RS |
| `pop.json` | IBGE, `https://servicodados.ibge.gov.br/api/v3/agregados/4714/periodos/2022/variaveis/93?localidades=N6[N3[43]]` |
| `pop10.json` | IBGE, agregado 202, período 2010, variável 93 |
| `pib23.json` | IBGE, agregado 5938, período 2023, variável 37 |
| `malha_ibge.json` | IBGE, `https://servicodados.ibge.gov.br/api/v3/malhas/estados/43?formato=application/vnd.geo%2Bjson&intrarregiao=municipio&qualidade=intermediaria` |
| `emendas/EmendasParlamentares_PorFavorecido.csv` | CGU, `https://portaldatransparencia.gov.br/download-de-dados/emendas-parlamentares/UNICO` |

`regioes.csv` foi extraído da tabela de municípios por COREDE e Região Funcional do Governo do RS. Ordem: `eleicoes.py`, `emendas.py`, `malha.py`. O painel não identifica partidos nem autores de emendas; só publica nomes de eleitos.
