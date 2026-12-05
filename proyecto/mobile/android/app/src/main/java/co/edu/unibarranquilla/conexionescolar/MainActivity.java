package co.edu.unibarranquilla.conexionescolar;

import android.app.DownloadManager;
import android.content.Context;
import android.net.Uri;
import android.os.Bundle;
import android.os.Environment;
import android.webkit.CookieManager;
import android.webkit.URLUtil;
import android.widget.Toast;

import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {
    @Override
    public void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        // El WebView no descarga archivos por si solo (PDF/Excel/CSV de los reportes). Se usa el DownloadManager de Android
        // y se le pasa la cookie de sesion, porque los reportes solo se entregan a un usuario con sesion iniciada.
        this.bridge.getWebView().setDownloadListener((url, userAgent, contentDisposition, mimeType, length) -> {
            String nombre = URLUtil.guessFileName(url, contentDisposition, mimeType);
            DownloadManager.Request pedido = new DownloadManager.Request(Uri.parse(url));
            String cookie = CookieManager.getInstance().getCookie(url);
            if (cookie != null) pedido.addRequestHeader("Cookie", cookie);
            pedido.addRequestHeader("User-Agent", userAgent);
            pedido.setMimeType(mimeType);
            pedido.setTitle(nombre);
            pedido.setNotificationVisibility(DownloadManager.Request.VISIBILITY_VISIBLE_NOTIFY_COMPLETED);
            pedido.setDestinationInExternalPublicDir(Environment.DIRECTORY_DOWNLOADS, nombre);
            ((DownloadManager) getSystemService(Context.DOWNLOAD_SERVICE)).enqueue(pedido);
            Toast.makeText(this, "Descargando " + nombre, Toast.LENGTH_SHORT).show();
        });
    }
}
