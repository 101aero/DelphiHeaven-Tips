object Form1: TForm1
  Caption = 'DelphiTip 03 - REST + JSON'
  ClientHeight = 470
  ClientWidth = 650
  Position = poScreenCenter
  object btnConsultar: TButton
    Left = 24
    Top = 24
    Width = 145
    Height = 33
    Caption = 'Consultar API'
    TabOrder = 0
    OnClick = btnConsultarClick
  end
  object lblEstado: TLabel
    Left = 200
    Top = 33
    Caption = 'Preparado'
  end
  object lblId: TLabel
    Left = 24
    Top = 88
    Caption = 'ID:'
  end
  object lblNombre: TLabel
    Left = 24
    Top = 116
    Caption = 'Usuario:'
  end
  object lblEmail: TLabel
    Left = 24
    Top = 144
    Caption = 'Email:'
  end
  object memJSON: TMemo
    Left = 24
    Top = 184
    Width = 602
    Height = 257
    ReadOnly = True
    ScrollBars = ssBoth
    TabOrder = 1
    WordWrap = False
  end
end
