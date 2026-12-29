# Desenvolvimento do Pampa e da Fronteira

Painel de indicadores econômicos e sociais de 42 municípios gaúchos, dos COREDEs Campanha, Fronteira Oeste e Sul, com recortes por COREDE e por associação de municípios.

**https://profpalmeira-create.github.io/desenvolvimento/**. Páginas próprias: educação, **https://profpalmeira-create.github.io/desenvolvimento/educacao/**, inovação regional (primeira edição, sem coleta automática), **https://profpalmeira-create.github.io/desenvolvimento/inovacao/**, e representatividade regional nos 497 municípios do Estado (sem coleta automática, ver `coleta/representatividade/`), **https://profpalmeira-create.github.io/desenvolvimento/representatividade/**

| Fonte | Script | Ritmo da fonte |
|---|---|---|
| IBGE: PIB, população, Censo 2022, Cadastro Central de Empresas, PAM, PPM | `coleta/des_ibge.py` | anual |
| Receita Federal, CNPJ | `coleta/des_cnpj.py` | mensal |
| Ministério do Trabalho, Novo Caged | `coleta/des_caged.py` | mensal |
| MDIC, Comex Stat por município | `coleta/des_comex.py` | mensal |
| Banco Central, Estban | `coleta/des_credito.py` | mensal |
| Tesouro Nacional, Siconfi | `coleta/des_fiscal.py` | anual |
| Aneel, Siga | `coleta/des_energia.py` | mensal |
| Inep: Censo Escolar (desde 2015), Censo da Educação Superior e Ideb | `coleta/des_educacao.py` | anual; Ideb a cada dois anos |
| DEE-RS (Idese) e MDS (Cadastro Único) | `coleta/des_social.py` | anual e mensal |

A coleta roda às terças e sextas. Para rodar na hora: aba **Actions**, "Atualizar dados e publicar o site", **Run workflow**. Se uma fonte falhar, o site mantém o último dado dela e a execução aparece com erro.

Só totais são publicados. Os arquivos brutos ficam em `raw/`, fora do repositório. Os municípios e recortes estão em `coleta/des_regiao.py`.

## Autoria

Elaborado por Eduardo Mauch Palmeira, Economista, Corecon-RS nº 6518. Referência metodológica: Banco de Dados da Zona Sul, Itepa/UCPel. Trabalho independente, sem vínculo com a UCPel.

## Direitos e uso

© 2026 Eduardo Mauch Palmeira. Todos os direitos reservados. O repositório é público para consulta, não é código aberto. É permitido citar, com indicação da autoria, do endereço do painel e da fonte oficial; reprodução, adaptação ou uso em produto ou serviço dependem de autorização prévia e por escrito. Condições completas em [LICENSE](LICENSE).

## Validação antes de publicar

1. Cada coletor recusa o que não reconhece (`coleta/des_*.py`).
2. `coleta/valida_dados.py` compara cada arquivo novo com a última versão validada: municípios e anos em falta, data que volta no tempo, valor negativo, unidade trocada, salto implausível. Arquivo recusado volta à versão anterior e a fonte aparece como falha em "Situação das fontes".
3. Os testes (`tests/`) e a abertura das páginas em navegador (`tests/navegador.py`) rodam antes de toda publicação. Se falharem com dado novo, sai a última versão validada; se falharem com mudança na página, nada é publicado.
4. Mudança grande e verdadeira: conferir na fonte e rodar a rotina à mão (Actions, "Atualizar dados e publicar o site", Run workflow), com o nome do arquivo no campo "aceitar".

`site/portal/` é o conteúdo do bloco da página "Pampa em Números" no Wix.
