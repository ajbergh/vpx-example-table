Option Explicit
Randomize

Const BallsPerGame = 3
Const ScoreBumper = 1000
Const ScoreSlingshot = 250
Const ScoreTarget = 500
Const ScoreBankBonus = 5000
Const ScoreSpinner = 150
Const ScoreRamp = 2500
Const ScoreScoopBase = 1500
Const ScoreScoopLit = 5000

Dim GameScore
Dim BallInPlay
Dim GameActive
Dim Target1Lit
Dim Target2Lit
Dim Target3Lit
Dim ScoopLit
Dim RampLit

Sub UpdateHUD()
    Dim statusText
    If GameActive Then
        statusText = "BALL " & CStr(BallInPlay) & " / " & CStr(BallsPerGame)
    Else
        statusText = "PRESS START"
    End If
    ScoreBox.Text = "ENGINEERING LAB" & vbCrLf & "SCORE: " & CStr(GameScore) & vbCrLf & statusText
End Sub

Sub SetGI(enabled)
    Dim lightObj, stateVal
    If enabled Then stateVal = 1 Else stateVal = 0
    For Each lightObj In GILights
        lightObj.State = stateVal
    Next
End Sub

Sub ResetTargets()
    Target1Lit = False
    Target2Lit = False
    Target3Lit = False
    InsertTarget1.State = 0
    InsertTarget2.State = 0
    InsertTarget3.State = 0
End Sub

Sub StartNewGame()
    GameScore = 0
    BallInPlay = 1
    GameActive = True
    ScoopLit = False
    RampLit = False
    InsertBumperBonus.State = 0
    InsertRampLit.State = 0
    InsertScoopLit.State = 0
    InsertShootAgain.State = 0
    ResetTargets
    SetGI True
    UpdateHUD
    BallRelease.CreateBall
    BallRelease.Kick 180, 2
End Sub

Sub Table1_Init()
    GameScore = 0
    BallInPlay = 0
    GameActive = False
    SetGI True
    ResetTargets
    UpdateHUD
    StartNewGame
End Sub

Sub Table1_KeyDown(ByVal keycode)
    If keycode = LeftFlipperKey Then
        LeftFlipper.RotateToEnd
        PlaySound "fx_flipper"
    End If
    If keycode = RightFlipperKey Then
        RightFlipper.RotateToEnd
        PlaySound "fx_flipper"
    End If
    If keycode = PlungerKey Then
        Plunger1.PullBack
    End If
    If keycode = StartGameKey And Not GameActive Then
        StartNewGame
    End If
    If keycode = LeftTiltKey Then Nudge 90, 2
    If keycode = RightTiltKey Then Nudge 270, 2
    If keycode = CenterTiltKey Then Nudge 0, 2
End Sub

Sub Table1_KeyUp(ByVal keycode)
    If keycode = LeftFlipperKey Then
        LeftFlipper.RotateToStart
    End If
    If keycode = RightFlipperKey Then
        RightFlipper.RotateToStart
    End If
    If keycode = PlungerKey Then
        Plunger1.Fire
        PlaySound "fx_launch"
    End If
End Sub

Sub AddScore(points)
    If Not GameActive Then Exit Sub
    GameScore = GameScore + points
    UpdateHUD
End Sub

Sub TriggerShooterLane_UnHit()
    InsertShootAgain.State = 0
End Sub

Sub BumperTopLeft_Hit()
    PlaySound "fx_bumper"
    AddScore ScoreBumper
    InsertBumperBonus.State = 1
End Sub

Sub BumperTopRight_Hit()
    PlaySound "fx_bumper"
    AddScore ScoreBumper
    InsertBumperBonus.State = 1
End Sub

Sub BumperBottom_Hit()
    PlaySound "fx_bumper"
    AddScore ScoreBumper
    InsertBumperBonus.State = 1
End Sub

Sub LeftSlingshot_Slingshot()
    PlaySound "fx_slingshot"
    AddScore ScoreSlingshot
End Sub

Sub RightSlingshot_Slingshot()
    PlaySound "fx_slingshot"
    AddScore ScoreSlingshot
End Sub

Sub CheckTargetBank()
    If Target1Lit And Target2Lit And Target3Lit Then
        AddScore ScoreBankBonus
        ScoopLit = True
        InsertScoopLit.State = 1
        ResetTargets
    End If
End Sub

Sub TargetLab1_Hit()
    PlaySound "fx_target"
    Target1Lit = True
    InsertTarget1.State = 1
    AddScore ScoreTarget
    CheckTargetBank
End Sub

Sub TargetLab2_Hit()
    PlaySound "fx_target"
    Target2Lit = True
    InsertTarget2.State = 1
    AddScore ScoreTarget
    CheckTargetBank
End Sub

Sub TargetLab3_Hit()
    PlaySound "fx_target"
    Target3Lit = True
    InsertTarget3.State = 1
    AddScore ScoreTarget
    CheckTargetBank
End Sub

Sub SpinnerMain_Spin()
    PlaySound "fx_spinner"
    AddScore ScoreSpinner
End Sub

Sub TriggerRampReturn_Hit()
    PlaySound "fx_target"
    RampLit = True
    InsertRampLit.State = 1
    FlasherRamp.Visible = True
    FlasherTimer.Enabled = False
    FlasherTimer.Enabled = True
    AddScore ScoreRamp
End Sub

Sub KickerScoop_Hit()
    PlaySound "fx_target"
    If ScoopLit Then
        AddScore ScoreScoopLit
        ScoopLit = False
        InsertScoopLit.State = 0
    Else
        AddScore ScoreScoopBase
    End If
    FlasherScoop.Visible = True
    FlasherTimer.Enabled = False
    FlasherTimer.Enabled = True
    ScoopTimer.Enabled = True
End Sub

Sub ScoopTimer_Timer()
    ScoopTimer.Enabled = False
    KickerScoop.Kick 150, 12
End Sub

Sub FlasherTimer_Timer()
    FlasherTimer.Enabled = False
    FlasherRamp.Visible = False
    FlasherScoop.Visible = False
End Sub

Sub Drain_Hit()
    Drain.DestroyBall
    PlaySound "fx_drain"
    If BallInPlay < BallsPerGame Then
        BallInPlay = BallInPlay + 1
        InsertShootAgain.State = 1
        UpdateHUD
        BallRelease.CreateBall
        BallRelease.Kick 180, 2
    Else
        GameActive = False
        UpdateHUD
    End If
End Sub
