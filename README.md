# 🦍🥋 Cria do Tatame – Pressão

Jogo de luta 2D e Action RPG de carreira sobre **Jiu-Jitsu Brasileiro posicional**, ambientado no Baixo Sul da Bahia e construído em Godot.

> **Ser forte é ser gentil.**  
> De cria pra cria. Luta. Disciplina. Evolução.

## Estado do projeto

| Camada | Estado |
|---|---|
| Runtime central | Implementado e auditado em `main` |
| Menu → Terreiro → combate → resultado → save | Coberto por smoke tests |
| Combate posicional, deck e IA de Davi | Implementados na base atual |
| Export Android ARM64 e Windows | Pipeline disponível; Android físico continua gate obrigatório |
| Cânone e combate v4 | Produzidos parcialmente em PRs; ainda exigem integração controlada |
| Arte, animação e áudio finais | Em produção; concept art e candidatos não contam como shipping |
| Jogo completo | Não concluído |

O repositório separa explicitamente seis estados: **especificado, implementado, integrado, validado automaticamente, testado por humano/aparelho e pronto para release**.

## Fonte única de verdade

```text
https://github.com/ringuemkt-rgb/cria-do-tatame
```

Este é o único repositório oficial do jogo. Código, dados, lore, arte, áudio, ferramentas, builds e planejamento devem convergir aqui. Protótipos vivem em branches; não em repositórios concorrentes.

## Identidade canônica

- **Protagonista:** Ruan “Macacão” Silva;
- **Origem:** Ituberá, Baixo Sul da Bahia;
- **Símbolo:** Gorila Silverback;
- **Estilo:** pressão, grip de ferro e top game dominante;
- **Poder:** Silverback Grip;
- **Facções ativas do cânone v4:** LEM, NTM e ALE;
- **Visual:** Pixel Art 16-bit 2.5D Regional Premium;
- **Plataformas-alvo:** Android ARM64 e Windows x86_64;
- **Engine:** Godot 4.3+; compatibilidade mínima atualmente auditada em 4.2.2.

Referências antigas a Caio Ravel ou Ruan “Cria” são legado e não entram em shipping.

## Fluxo jogável obrigatório

```text
Main Menu
→ Terreiro da Luta
→ treino/deck
→ combate
→ resultado
→ Cria Live
→ avanço da semana
→ save
→ retorno ao Terreiro
```

A prioridade é manter esse fluxo funcionando antes de expandir o mundo.

## Estrutura do repositório

```text
.
├── .github/             # CI, templates e CODEOWNERS
├── .agents/             # skills e instruções operacionais
├── assets/              # assets aprovados e candidatos claramente separados
├── data/                # dados, schemas e contratos executáveis
├── docs/                # cânone, arquitetura, produção e QA
├── scenes/              # cenas Godot
├── src/                 # runtime Godot
├── tests/               # smokes e regressões
├── tools/               # auditoria, build e produção offline
├── production/          # lotes e controle de produção
├── reports/             # evidências e relatórios versionáveis
├── project.godot
├── export_presets.cfg
├── AGENTS.md
├── CONTRIBUTING.md
└── README.md
```

Não crie uma segunda árvore de jogo, outro `project.godot`, outro runtime ou frontend concorrente.

## Começando

### Pré-requisitos

- Godot 4.3+;
- Node.js 20+;
- Python 3.10+;
- JDK 17 e Android SDK para exportação Android.

### Clone

```bash
git clone https://github.com/ringuemkt-rgb/cria-do-tatame.git
cd cria-do-tatame
```

### Validação completa

```bash
npm run quality
```

O quality gate verifica governança, JSON, referências de dados, animações, estrutura, runtime, release readiness, contrato supremo e deck.

### Godot headless

```bash
godot --headless --editor --path . --quit
godot --headless --path . --script res://tests/runtime_smoke.gd
```

### Abrir no editor

Abra `project.godot` e execute a cena principal configurada:

```text
res://scenes/main_menu/MainMenu.tscn
```

## Builds

### Pacote leve para teste em desktop

Sem baixar templates de exportação, usando Godot Standard 4.2.2:

```bash
npm run quality
python tools/build/build_playtest_pack.py --godot /caminho/para/godot
```

O ZIP em `reports/build/playtest/CriaDoTatame-playtest.zip` contém o PCK,
instruções e logs de testes executados no pacote fora da árvore de fontes.
Requer o executável Godot da versão indicada em `validation.json`; não é APK
nem release final. O workflow **Cria Runtime Audit** também publica esse artefato.
Revisão visual e teste Android físico continuam pendentes.

### Web mobile — candidato de playtest (Godot 4.3)

O contrato supremo inclui `web` como plataforma-alvo. Este preset usa o
mesmo projeto Godot, renderer Compatibility (WebGL 2.0), exportação sem
threads e sem backend obrigatório. Não é um segundo jogo ou release.

Com Godot 4.3 Standard e os templates de exportação da mesma versão:

```bash
python tools/build/build_web_playtest.py --godot /caminho/para/godot
python -m http.server 8000 --bind 127.0.0.1 --directory reports/build/web-playtest/site
```

Abra http://127.0.0.1:8000 no navegador da máquina que exportou. O relatório
`reports/build/web-playtest/validation.json` registra SHA-256, tamanho,
commit e checks. O workflow **Web Mobile Playtest** publica somente
evidências de QA; não hospeda nem distribui os arquivos do jogo.

O teste headless do PCK exportado não prova funcionamento no navegador.
Antes de publicar: validar WebGL 2.0, carregamento, áudio após gesto,
touch em landscape e portrait, fluxo Menu → Terreiro → combate →
resultado → semana/save → reload, persistência do navegador (IndexedDB),
desempenho no celular físico, licenças dos assets e aprovação humana.
Hospedagem HTTPS é etapa posterior aos gates; não há link público de jogo
certificado. Rollback: reverter o lote Web; saves e autoloads não mudam.

Referência técnica: [Godot 4.3 — Exporting for the Web](https://docs.godotengine.org/en/4.3/tutorials/export/exporting_for_web.html).

### Android no Windows

```powershell
powershell -ExecutionPolicy Bypass -File .\tools\build\check_environment.ps1
powershell -ExecutionPolicy Bypass -File .\tools\build\build_android_debug.ps1
```

Exportar e instalar em aparelho conectado:

```powershell
powershell -ExecutionPolicy Bypass -File .\tools\build\build_android_debug.ps1 -Install
```

### Android no Linux

```bash
bash tools/build/build_android_debug.sh
```

### Windows

```powershell
powershell -ExecutionPolicy Bypass -File .\tools\build\build_windows_debug.ps1
```

Um APK não é considerado pronto apenas porque foi exportado. O gate exige instalação, toque, fluxo completo, save após reinício e medições em aparelho físico.

## Produção visual e audiovisual

Inventário canônico:

```text
data/visual/production_manifest_v02.json
```

Gerar fila de produção existente:

```bash
npm run assets:queue
```

Cada asset final precisa de origem/licença, metadata, preview, QA e integração em uma cena real. Técnicas de Jiu-Jitsu são animações pareadas: atacante e defensor compartilham pivôs, timing e `sync_map`.

Concept art, mockup, prompt, spritesheet bruto ou fila JSONL não são assets finais.

### Visual Foundry v1 — 3D → Sprite

`tools/visual_foundry/` adiciona uma camada de fabricação visual para usar masters 3D como intermediários de produção sem transformar o jogo em 3D e sem criar um pipeline paralelo.

Fluxo:

```text
referência / concept
→ master 3D
→ retopo + material
→ rig + animação
→ render ortográfico RGBA
→ pixel pass
→ Sprite Forge existente
→ Godot
```

A Foundry cobre personagens, técnicas pareadas, arenas e UI a partir do mesmo manifesto canônico.

Gerar a fila determinística completa:

```bash
python tools/visual_foundry/build_foundry_queue.py
```

Validar o contrato:

```bash
python tools/visual_foundry/validate_visual_foundry_v1.py
python -m unittest discover -s tests -p 'test_visual_foundry_v1.py'
```

Ferramentas externas como TripoSG, TripoSR, TRELLIS.2, UniRig, Instant Meshes e QuadriFlow permanecem classificadas como **candidatas** até passarem por licença, instalação reproduzível, benchmark, exportação e QA. Blender é o DCC preferencial da camada. Nenhuma delas entra como dependência do runtime.

Documentação completa: [`docs/production/VISUAL_FOUNDRY_V1.md`](docs/production/VISUAL_FOUNDRY_V1.md).

## Documentação essencial

- [`docs/INDEX.md`](docs/INDEX.md) — índice canônico;
- [`docs/REPOSITORY_GOVERNANCE.md`](docs/REPOSITORY_GOVERNANCE.md) — branches, PRs e fonte única;
- [`docs/ROADMAP.md`](docs/ROADMAP.md) — sequência oficial de construção;
- [`AGENTS.md`](AGENTS.md) — regras para agentes;
- [`CONTRIBUTING.md`](CONTRIBUTING.md) — fluxo de colaboração;
- [`docs/CRIA_DO_TATAME_SUPREME_BUILD_SPEC_V1.md`](docs/CRIA_DO_TATAME_SUPREME_BUILD_SPEC_V1.md) — escopo completo;
- [`data/production/supreme_build_contract_v01.json`](data/production/supreme_build_contract_v01.json) — metas e release gates;
- [`docs/qa/RUNTIME_AUDIT_V08.md`](docs/qa/RUNTIME_AUDIT_V08.md) — auditoria do runtime;
- [`docs/production/APK_VISUAL_COMPLETION_PLAN_V09.md`](docs/production/APK_VISUAL_COMPLETION_PLAN_V09.md) — Definition of Done Android e audiovisual;
- [`docs/production/VISUAL_FOUNDRY_V1.md`](docs/production/VISUAL_FOUNDRY_V1.md) — fabricação 3D→sprite, ferramentas e gates.

## Contribuição

1. Leia `CONTRIBUTING.md`;
2. abra uma issue usando o formulário adequado;
3. trabalhe em branch com prefixo aprovado;
4. entregue um lote pequeno e integrado;
5. execute `npm run quality`;
6. abra PR com testes, riscos e rollback.

A `main` deve permanecer bootável. Novos managers, engines ou sistemas concorrentes são proibidos sem plano de migração e adapter aprovado.

## Segurança e licenças

Não versione tokens, `.env`, keystore, senha, dados pessoais, modelos gigantes ou assets sem licença. Consulte [`SECURITY.md`](SECURITY.md).

Gameplay crítico funciona offline. Serviços externos e IA são opcionais e não controlam o combate em tempo real.

## Próximo objetivo

Consolidar o runtime v4 em lotes seguros e fechar o **vertical slice ouro Ruan × Davi**: Terreiro, deck, Arena do Dique, combate completo, Cria Live, save/reload, touch, áudio e arte representativa rodando em Android físico com desempenho aprovado.
