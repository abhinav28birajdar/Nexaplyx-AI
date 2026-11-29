!macro customInstall
  WriteRegStr HKCU "Software\Google\Chrome\NativeMessagingHosts\com.nexaplyx.agent" "" "$INSTDIR\resources\chrome-native-host.json"
!macroend

!macro customUnInstall
  ReadRegStr $0 HKCU "Software\Google\Chrome\NativeMessagingHosts\com.nexaplyx.agent" ""
  StrCmp $0 "$INSTDIR\resources\chrome-native-host.json" 0 +2
  DeleteRegKey HKCU "Software\Google\Chrome\NativeMessagingHosts\com.nexaplyx.agent"
!macroend
