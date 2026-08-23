# DelphiTip 02 — Exception Logging

Ejemplo VCL para registrar excepciones en un archivo `application.log`.

## Archivos

- `DelphiTip02.dpr`
- `Principal.pas`
- `Principal.dfm`
- `Logger.pas`

## Uso

1. Abre `DelphiTip02.dpr` en Delphi 12.1.
2. Compila y ejecuta.
3. Pulsa **Provocar error**.
4. Se genera `application.log` junto al ejecutable.

El ejemplo provoca intencionadamente una división por cero para demostrar
la captura y el registro de excepciones.
