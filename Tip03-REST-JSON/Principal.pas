unit Principal;
interface
uses Winapi.Windows, Winapi.Messages, System.SysUtils, System.Classes, System.JSON,
 System.Net.HttpClient, System.Net.URLClient, Vcl.Graphics, Vcl.Controls, Vcl.Forms,
 Vcl.Dialogs, Vcl.StdCtrls;
type
 TForm1 = class(TForm)
  btnConsultar: TButton; lblEstado, lblId, lblNombre, lblEmail: TLabel; memJSON: TMemo;
  procedure btnConsultarClick(Sender: TObject);
 private procedure MostrarUsuario(const AJSON: string);
 end;
var Form1: TForm1;
implementation
{$R *.dfm}
const API_URL='https://jsonplaceholder.typicode.com/users/1';

procedure TForm1.btnConsultarClick(Sender: TObject);
var C:THTTPClient; R:IHTTPResponse; S:string;
begin
 btnConsultar.Enabled:=False; lblEstado.Caption:='Consultando API...'; memJSON.Clear;
 C:=THTTPClient.Create;
 try
  try
   R:=C.Get(API_URL);
   lblEstado.Caption:=Format('HTTP %d - %s',[R.StatusCode,R.StatusText]);
   if (R.StatusCode<200) or (R.StatusCode>=300) then
    raise Exception.CreateFmt('La API devuelve el codigo HTTP %d.',[R.StatusCode]);
   S:=R.ContentAsString(TEncoding.UTF8);
   memJSON.Lines.Text:=S;
   MostrarUsuario(S);
  except on E:Exception do
   begin lblEstado.Caption:='Error'; ShowMessage('No se puede completar la consulta:'+sLineBreak+E.Message); end;
  end;
 finally C.Free; btnConsultar.Enabled:=True; end;
end;

procedure TForm1.MostrarUsuario(const AJSON:string);
var V:TJSONValue; O:TJSONObject;
begin
 V:=TJSONObject.ParseJSONValue(AJSON);
 if not Assigned(V) then raise Exception.Create('La respuesta no contiene JSON valido.');
 try
  if not (V is TJSONObject) then raise Exception.Create('La respuesta JSON no es un objeto.');
  O:=TJSONObject(V);
  lblId.Caption:='ID: '+O.GetValue<Integer>('id').ToString;
  lblNombre.Caption:='Usuario: '+O.GetValue<string>('name');
  lblEmail.Caption:='Email: '+O.GetValue<string>('email');
 finally V.Free; end;
end;
end.
