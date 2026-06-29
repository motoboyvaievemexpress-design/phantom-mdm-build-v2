# PHANTOM Admin Agent (Android)

Este é o componente Android que atua como **Device Policy Controller (DPC)**. Ele deve ser compilado usando Android Studio.

## Estrutura do Manifest (AndroidManifest.xml)
```xml
<receiver
    android:name=".PhantomDeviceAdminReceiver"
    android:label="PHANTOM Admin"
    android:description="@string/device_admin_description"
    android:permission="android.permission.BIND_DEVICE_ADMIN">
    <meta-data
        android:name="android.app.device_admin"
        android:resource="@xml/device_admin_policies" />
    <intent-filter>
        <action android:name="android.app.action.DEVICE_ADMIN_ENABLED" />
    </intent-filter>
</receiver>
```

## Código do Receiver (PhantomDeviceAdminReceiver.java)
```java
package im.phantom.admin;

import android.app.admin.DeviceAdminReceiver;
import android.content.Context;
import android.content.Intent;
import android.widget.Toast;

public class PhantomDeviceAdminReceiver extends DeviceAdminReceiver {
    @Override
    public void onEnabled(Context context, Intent intent) {
        Toast.makeText(context, "PHANTOM Admin Ativado", Toast.LENGTH_SHORT).show();
    }
}
```

## Políticas (res/xml/device_admin_policies.xml)
```xml
<device-admin>
    <uses-policies>
        <limit-password />
        <watch-login />
        <reset-password />
        <force-lock />
        <wipe-data />
        <expire-password />
        <encrypted-storage />
        <disable-camera />
    </uses-policies>
</device-admin>
```

## Como Provisionar como Device Owner (Legítimo)
Para que o app tenha controle total (como bloquear reset de fábrica), ele deve ser definido como **Device Owner**.
1. Instale o APK no dispositivo.
2. Execute o seguinte comando via ADB:
   `adb shell dpm set-device-owner im.phantom.admin/.PhantomDeviceAdminReceiver`

*Nota: O dispositivo deve estar sem contas (Google/Samsung) configuradas para que este comando funcione.*
