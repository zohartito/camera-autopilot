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
    private boolean localNetworkMissing;

    @Override
    public void onCreate(Bundle savedInstanceState) {
        registerPlugin(AutopilotMediaPlugin.class);
        super.onCreate(savedInstanceState);
        EdgeToEdge.enable(this);
        localNetworkMissing = Build.VERSION.SDK_INT >= 37 && checkSelfPermission(LOCAL_NETWORK) != PackageManager.PERMISSION_GRANTED;
        if (localNetworkMissing) {
            requestPermissions(new String[] { LOCAL_NETWORK }, LOCAL_NETWORK_REQUEST);
        }
    }

    // Runs after the permission dialog closes and after a return from Settings.
    @Override
    public void onResume() {
        super.onResume();
        if (localNetworkMissing && checkSelfPermission(LOCAL_NETWORK) == PackageManager.PERMISSION_GRANTED && getBridge() != null) {
            localNetworkMissing = false;
            getBridge().reload();
        }
    }
}
