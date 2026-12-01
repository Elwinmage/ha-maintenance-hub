<p align="center">
  <img src="../../custom_components/maintenance_hub/brand/logo.png" alt="Maintenance Hub" width="420">
</p>

# Maintenance Hub
> <a href="https://elwinmage.github.io/elwintech/pt/"><img src="https://raw.githubusercontent.com/Elwinmage/elwintech/main/assets/icones/ha-house-view-component.webp" height="24" align="absmiddle" alt="ElwinTech" /></a> Faz parte do [**ElwinTech**](https://elwinmage.github.io/elwintech/pt/) — toda a casa no Home Assistant, com a sua vista 3D animada: edifício, água, aquário, manutenção e infraestrutura.

[![GH-release](https://img.shields.io/github/v/release/Elwinmage/ha-maintenance-hub.svg?style=flat-square)](https://github.com/Elwinmage/ha-maintenance-hub/releases)
[![GH-last-commit](https://img.shields.io/github/last-commit/Elwinmage/ha-maintenance-hub.svg?style=flat-square)](https://github.com/Elwinmage/ha-maintenance-hub/commits/main)
[![ruff](https://img.shields.io/github/actions/workflow/status/Elwinmage/ha-maintenance-hub/main.yml?branch=main&style=flat-square&label=ruff)](https://github.com/Elwinmage/ha-maintenance-hub/actions/workflows/main.yml)
[![hassfest + HACS](https://img.shields.io/github/actions/workflow/status/Elwinmage/ha-maintenance-hub/hass_and_hacs.yml?branch=main&style=flat-square&label=hassfest%20%2B%20HACS)](https://github.com/Elwinmage/ha-maintenance-hub/actions/workflows/hass_and_hacs.yml)
[![Coverage](../../badges/coverage.svg)](https://github.com/Elwinmage/ha-maintenance-hub/actions/workflows/main.yml)
[![Marketplace Badge](https://img.shields.io/badge/Marketplace-Custom-41BDF5.svg?style=flat-square)](https://github.com/Elwinmage/ha-maintenance-hub)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](https://opensource.org/licenses/MIT)

**Idiomas disponíveis:**
[<img src="https://flagcdn.com/48x36/fr.png" width="24" height="18" alt="Français" />](../fr/README.fr.md)
[<img src="https://flagcdn.com/48x36/gb.png" width="24" height="18" alt="English" />](../../README.md)
[<img src="https://flagcdn.com/48x36/es.png" width="24" height="18" alt="Español" />](../es/README.es.md)
[<img src="https://flagcdn.com/48x36/de.png" width="24" height="18" alt="Deutsch" />](../de/README.de.md)
[<img src="https://flagcdn.com/48x36/pl.png" width="24" height="18" alt="Polski" />](../pl/README.pl.md)
[<img src="https://flagcdn.com/48x36/pt.png" width="24" height="18" alt="Português" />](README.pt.md)
[<img src="https://flagcdn.com/48x36/it.png" width="24" height="18" alt="Italiano" />](../it/README.it.md)
[<img src="https://flagcdn.com/48x36/nl.png" width="24" height="18" alt="Nederlands" />](../nl/README.nl.md)

Acompanhe a manutenção periódica da sua casa no Home Assistant — piscina,
aquecimento, ar condicionado, eletrodomésticos, jardim — e veja tudo num único
cartão.

> A interface da integração e o catálogo existem em inglês e em francês. Os
> nomes dos menus e das entidades são citados aqui em inglês, tal como aparecem.

- **Locais → dispositivos → tarefas**: casa principal, casa de férias,
  piscina…; cada dispositivo é um dispositivo do Home Assistant já existente ou
  um a que dá o nome.
- **Um catálogo de equipamentos partilhado**: mais de cem tarefas prontas a
  usar e cerca de quarenta tipos de equipamento (bomba de piscina, eletrolisador
  de sal, bomba de calor de piscina, caldeira, ar condicionado, detetores de
  fumo, rega…), em inglês e em francês, descarregados e mantidos atualizados
  pela integração.
- **Deslizante ou sazonal**: «de 2 em 2 semanas desde a última vez», ou «todos
  os anos a 15 de outubro» (invernagem, revisão da caldeira…).
- **Obrigações regulamentares** assinaladas (revisão da caldeira, limpeza da
  chaminé, revisão da bomba de calor / do ar condicionado…).
- **Um sensor por tarefa**: o seu estado é a data-limite, pelo que um simples
  acionador `time` dispara sobre ele.
- **Uma lista de tarefas por local** com as tarefas a vencer em breve; assinalar
  um item regista a manutenção.
- **O cartão vem com a integração**: nada a acrescentar aos recursos do seu
  painel. Mostra também as tarefas de aquário de
  [ha-reefbeat-component](https://github.com/Elwinmage/ha-reefbeat-component),
  [ha-aquamedic-component](https://github.com/Elwinmage/ha-aquamedic-component)
  e [reef_maintenance](https://github.com/Elwinmage/ha-reef-maintenance-component).

<p align="center">
  <img src="../images/card.png" alt="O cartão Maintenance Hub: as tarefas agrupadas por local e por dispositivo, com dados de demonstração" width="548">
</p>

## Instalação

HACS → ⋮ → *Custom repositories* → `https://github.com/Elwinmage/ha-maintenance-hub`,
categoria **Integration**. Instale, reinicie o Home Assistant e depois
*Configuração → Dispositivos & serviços → Adicionar integração → Maintenance Hub*.

## Configuração

1. **Crie um local** (uma entrada de integração por local).
2. **Configure** a entrada → *Add a device*:
   - escolha um dispositivo do Home Assistant existente, ou escreva um nome;
   - escolha, se quiser, um tipo de equipamento do catálogo: as suas tarefas
     ficam pré-selecionadas. As duas listas estão agrupadas como o catálogo,
     *Pool › Pool pump › Pre-filter basket*;
   - assinale tarefas do catálogo e/ou escreva as suas, uma por campo:
     `Grease the shaft` (todos os meses) ou `Grease the shaft ; 6 ; months`.
3. Ajuste as frequências a partir do cartão (ícone de calendário em cada linha).

## Cartão

```yaml
type: custom:maintenance-hub-card
title: Maintenance          # opcional
locations: []               # identificadores ou nomes das entradas, vazio = todos os locais
include_reef: true          # mostrar também as tarefas de aquário
reef_location: Aquarium     # nome do grupo aquário
sort: device                # device | due
hide_ok: false
hide_muted: false
show_reset: true
show_notify: true
show_interval: true
```

Tudo está disponível no editor visual.

## Serviços

| Serviço | Campos |
|---|---|
| `maintenance_hub.reset` | `entity_id`, `last_reset` (opcional) |
| `maintenance_hub.set_frequency` | `entity_id`, `unit` (days, weeks, months, years), `value`, `anchor` (`MM-DD`, só anos, vazio para o apagar) |
| `maintenance_hub.set_notify` | `entity_id`, `notify` |

Exemplo, a partir de uma etiqueta NFC colada na bomba da piscina:

```yaml
action: maintenance_hub.reset
target:
  entity_id: sensor.pool_pump_clean_pump_pre_filter_basket
```

## O catálogo de equipamentos

As tarefas e os tipos de equipamento vêm da secção `equipment` do
[reeftech-catalog](https://github.com/Elwinmage/reeftech-catalog), descarregada
pela integração e partilhada com todas as outras integrações que a leem
(`reef_maintenance`, `redsea`): um único download para todos, e uma atualização
vista por todos. Antes do primeiro download, e sem ligação, é usada a cópia
fornecida com a integração.

Um local tem as entidades do catálogo: *Equipment catalog* (atualização
disponível), *Automatic catalog updates* (interruptor) e *Update catalog now*
(botão).

**Acrescentar uma tarefa ou um tipo de equipamento** faz-se com o
[catalog-editor](https://github.com/Elwinmage/catalog-editor): escreve-os na
camada de utilizador partilhada, onde são tidos em conta de imediato, e propõe
submetê-los ao catálogo através de um pull request.

Um `maintenance_hub/catalog.json` próprio já não é lido (as versões anteriores
ao catálogo partilhado tinham um); passe as suas tarefas para o editor.

## Desenvolvimento

- Integração: `pytest` (100 % de cobertura), `ruff`, `pyright`.
- Cartão: `frontend/` (Lit + [ha-maintenance-ui](https://github.com/Elwinmage/ha-maintenance-ui)).
  `npm run build` escreve o bundle em
  `custom_components/maintenance_hub/frontend/`, que está versionado.
- Conceção: [doc/SPEC.md](../../doc/SPEC.md).
