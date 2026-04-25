---
name: api-design
description: REST + gRPC API design patterns used at Qvantel.
---

# API Design

Apply these conventions when designing a new endpoint or RPC. They're the
patterns the platform team enforces; deviating requires an ADR.

## Resource shape

- **Nouns, not verbs.** `POST /orders/{id}/refunds` over `POST /refundOrder`.
- **Plural collections.** `/orders`, `/refunds`, `/customers` — even when it
  feels weird at the singleton ("/configuration" is fine; "/configurations"
  would be wrong because it's not a collection).
- **Nest at most one level.** `/orders/{id}/refunds` is fine.
  `/customers/{cid}/orders/{oid}/refunds/{rid}` is not — flatten with a
  query parameter or a top-level resource.
- **IDs are opaque strings.** Never expose a database integer as a public ID.

## Versioning

- gRPC: package-level (`qvantel.billing.v1`, `…v2`). Never mix versions in
  one package.
- REST: URI versioning (`/v1/orders`). Don't version with headers — they're
  invisible in logs and break common tooling.
- Within a version: only **additive** changes. Adding a field is fine;
  renaming or removing one is a breaking change and gets a new version.

## Error shape (REST)

```json
{
  "code": "ORDER_NOT_FOUND",
  "message": "no order with id ord_…",
  "details": { "id": "ord_…", "tenant": "telco-x" }
}
```

`code` is a stable enum string the client can branch on. `message` is for
humans. `details` is structured context, never a stack trace.

HTTP status codes match the failure mode:
- `400` bad request shape, `401` unauth, `403` forbidden, `404` missing,
  `409` conflict, `422` validation failure, `429` rate-limited, `503`
  upstream down. `500` only for genuinely unexpected.

## Idempotency

Any non-GET endpoint that creates state must accept an `Idempotency-Key`
header. Server stores `(key, response)` for at least 24h; replays return
the same body without re-running side effects.

## Pagination

Cursor-based, never offset-based. Response includes `next_cursor` (opaque)
and clients pass it back as `?cursor=…`. Never expose total counts unless
the table is small and bounded.

## Auth

Service-to-service uses mTLS via the platform sidecar. End-user calls go
through the gateway, which exchanges OIDC tokens for an internal JWT. Never
accept user-supplied JWTs directly at a backend service.
