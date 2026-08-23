object Form1: TForm1
  Left = 0
  Top = 0
  Caption = 'DelphiTip 02 - Exception Logging'
  ClientHeight = 330
  ClientWidth = 560
  Position = poScreenCenter
  TextHeight = 15
  object btnProvocarError: TButton
    Left = 24
    Top = 24
    Width = 145
    Height = 33
    Caption = 'Provocar error'
    TabOrder = 0
    OnClick = btnProvocarErrorClick
  end
  object memResultado: TMemo
    Left = 24
    Top = 80
    Width = 512
    Height = 225
    Lines.Strings = (
      'Preparado.')
    ScrollBars = ssVertical
    TabOrder = 1
  end
end
