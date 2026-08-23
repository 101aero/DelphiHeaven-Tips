program DelphiTip02;

uses
  Vcl.Forms,
  Principal in 'Principal.pas' {Form1},
  Logger in 'Logger.pas';

{$R *.res}

begin
  Application.Initialize;
  Application.MainFormOnTaskbar := True;
  Application.CreateForm(TForm1, Form1);
  Application.Run;
end.
