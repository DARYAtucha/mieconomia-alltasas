# mieconomia-alltasas

Cada 5 minutos, GitHub Actions descarga todas las tasas desde
[taso-api](https://github.com/TASALO-TEAM/taso-api) y las publica como JSON
estatico en la rama `data`. Tu app solo lee esos archivos.

## URLs para la app

Cambia `TU_USUARIO` por tu usuario de GitHub:

```
https://raw.githubusercontent.com/TU_USUARIO/mieconomia-alltasas/data/latest.json
https://raw.githubusercontent.com/TU_USUARIO/mieconomia-alltasas/data/meta.json
```

| Archivo | Contenido |
|---|---|
| `latest.json` | Todo combinado (elToque, CADECA, BCC, Binance) con indicador de cambio |
| `eltoque.json` | Tasas de elToque |
| `cadeca.json` | CADECA (compra/venta) |
| `bcc.json` | Banco Central (oficial) |
| `cubanomic.json` | USD/EUR/MLC de Cubanomic |
| `history_local.json` | Historico local (por defecto 7 dias) |
| `meta.json` | Fecha de actualizacion, fuente, que archivos se actualizaron y cuales fallaron |

Si un endpoint falla, su archivo conserva el dato anterior y aparece en `meta.failed`.
Revisa `meta.updated_at` en tu app para saber que tan fresco es el dato.

## Variables opcionales

En el repo: Settings > Secrets and variables > Actions > pestaña Variables.

| Variable | Para que sirve | Por defecto |
|---|---|---|
| `TASO_API_URL` | Otra instancia de taso-api (por ejemplo, la tuya) | `http://tasalo.duckdns.org:8040` |
| `HISTORY_DAYS` | Dias de historico | `7` |
| `FETCH_IMAGE` | `true` para guardar tambien la imagen de elToque | desactivado |

## Notas

- El repo debe ser **publico**: en privado los minutos gratis de Actions no alcanzan para correr cada 5 min.
- GitHub ejecuta los cron "cuando puede": en la practica puede tardar entre 5 y 15 min o saltarse alguna ejecucion.
- `raw.githubusercontent.com` cachea unos 5 min, asi que el dato puede verse hasta ~10 min viejo.
- La API publica de taso-api no es tuya: si cae, tus datos dejan de actualizarse. Para algo serio, monta tu propia instancia.
- Respeta los terminos de elToque (citar la fuente; no redistribuir su API a terceros).
