package com.zohar.autopilot;

import android.content.pm.PackageManager;
import android.os.Build;
import android.os.Bundle;
import androidx.activity.EdgeToEdge;
import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {

    // Android 17 (API 37) blocks local-network hosts, including the server.url page itself,
    // until this is granted. The page cannot ask for it because it never loads.
    private static final String LOCAL_NETWORK = "android.permission.ACCESS_LOCAL_NETWORK";
    private static final int LOCAL_NETWORK_REQUEST = 3701;

    @Override
    public void onCreate(Bundle savedInstanceState) {
        registerPlugin(AutopilotMediaPlugin.class);
        super.onCreate(savedInstanceState);
        EdgeToEdge.enable(this);
        if (Build.VERSION.SDK_INT >= 37 && checkSelfPermission(LOCAL_NETWORK) != PackageManager.PERMISSION_GRANTED) {
            requestPermissions(new String[] { LOCAL_NETWORK }, LOCAL_NETWORK_REQUEST);
        }
    }

    @Override
    public void onRequestPermissionsResult(int requestCode, String[] permissions, int[] grantResults) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults);
        boolean granted = grantResults.length > 0 && grantResults[0] == PackageManager.PERMISSION_GRANTED;
        if (requestCode == LOCAL_NETWORK_REQUEST && granted && getBridge() != null) {
            getBridge().reload();
        }
    }
}
