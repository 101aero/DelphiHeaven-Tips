unit Principal;

interface

uses
  Winapi.Windows,
  Winapi.Messages,
  System.SysUtils,
  System.Variants,
  System.Classes,
  Vcl.Graphics,
  Vcl.Controls,
  Vcl.Forms,
  Vcl.Dialogs,
  Vcl.StdCtrls,
  Logger;

type
  TForm1 = class(TForm)
    btnProvocarError: TButton;
    memResultado: TMemo;
    procedure btnProvocarErrorClick(Sender: TObject);
  private
    procedure MostrarInformacionLog;
  public
  end;

var
  Form1: TForm1;

implementation

{$R *.dfm}

procedure TForm1.btnProvocarErrorClick(Sender: TObject);
var
  A: Integer;
  B: Integer;
  Resultado: Integer;
begin
  memResultado.Clear;

  A := 10;
  B := 0;

  memResultado.Lines.Add('Iniciando operación...');

  try
    Resultado := A div B;
    memResultado.Lines.Add('Resultado: ' + Resultado.ToString);
  except
    on E: Exception do
    begin
      RegistrarExcepcion('División de ejemplo', E);
      memResultado.Lines.Add('Se ha producido una excepción.');
      memResultado.Lines.Add('Tipo: ' + E.ClassName);
      memResultado.Lines.Add('Mensaje: ' + E.Message);
      memResultado.Lines.Add('');
      MostrarInformacionLog;
    end;
  end;
end;

procedure TForm1.MostrarInformacionLog;
begin
  memResultado.Lines.Add('La excepción se ha registrado en:');
  memResultado.Lines.Add(ObtenerRutaLog);
end;

end.
