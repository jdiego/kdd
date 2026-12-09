# SPEC-0007 — Painel de matriz de permissões

**Status:** Approved
**Date:** 2026-08-02
**Areas:** authorization
**Components:** api/apps/censo/api, api/apps/censo/services/permissoes, frontend/src/routes/admin
**Related:** None
**Supersedes:** None
**Tracking:** None

---

## Contexto

Hoje a matriz de permissões (papel × capacidade) só existe no código, no
registry. Gestores centrais não conseguem ver quem pode o quê sem abrir o repositório,
e cada dúvida vira um pedido de suporte.

## Decisão

Expor a matriz por uma API de leitura e consumi-la numa tela de administração.

### Backend

- `GET /api/v2/permissoes/matriz` devolve `{papeis: [...], capacidades: [...], matriz: [[bool]]}`
  derivado do registry em tempo de request — sem tabela nova, sem risco de divergir do código.
- Cada célula responde **se o papel detém a capacidade**, não sob que condições a exerce.
  Capacidade que o registry restringe por escopo — área, unidade, ciclo — aparece como detida, e
  a condição de escopo não é representada.
- A resposta é cacheada por 5 minutos.
- Acesso restrito a `GestorCentral`.

### Frontend

- Tela `/admin/permissoes` renderiza a matriz como grade, papéis nas colunas e
  capacidades nas linhas.
- Filtro por texto sobre capacidades.
- Estados de carregamento e de erro seguem o padrão GOV.BR já usado em `/admin`.

A tela não tem valor sem o endpoint, e o endpoint não tem consumidor sem a tela:
a entrega só existe quando as duas partes estão no ar.

## Não-objetivos

- **Exibir condição de escopo.** O painel é um mapa de quais capacidades cada papel detém, não um
  simulador de autorização. Quem precisa saber se um ator específico pode agir sobre um recurso
  específico consulta o registry, que segue sendo a fonte da verdade.
- **Editar permissões.** A matriz é somente leitura; alterar papel ou capacidade continua sendo
  mudança de código.

## Verificação

Gestor central abre `/admin/permissoes` e vê a matriz que o registry produz.
Papel não-gestor recebe 403.
