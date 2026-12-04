package ph.lutonii.inay;
import android.app.Activity;
import android.app.AlertDialog;
import android.os.Bundle;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.webkit.WebResourceRequest;
import android.view.View;
import android.view.WindowInsets;
import android.view.WindowManager;
import android.view.WindowInsetsController;
import android.os.Build;
public class MainActivity extends Activity {
    private WebView game;
    private AlertDialog exitDialog;
    private boolean backPending;
    private void immersive(){
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_FULLSCREEN);
        if(Build.VERSION.SDK_INT>=30){
            WindowInsetsController c=getWindow().getInsetsController();
            if(c!=null){c.hide(WindowInsets.Type.systemBars());c.setSystemBarsBehavior(WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE);}
        }else getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_FULLSCREEN|View.SYSTEM_UI_FLAG_HIDE_NAVIGATION|View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY|View.SYSTEM_UI_FLAG_LAYOUT_STABLE|View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN|View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION);
    }
    @Override public void onCreate(Bundle state){
        super.onCreate(state);
        game=new WebView(this);
        game.setBackgroundColor(0xff183a30);
        game.setOverScrollMode(View.OVER_SCROLL_NEVER);
        game.setVerticalScrollBarEnabled(false);
        game.setHorizontalScrollBarEnabled(false);
        game.getSettings().setJavaScriptEnabled(true);
        game.getSettings().setDomStorageEnabled(true);
        game.getSettings().setAllowFileAccessFromFileURLs(false);
        game.getSettings().setAllowUniversalAccessFromFileURLs(false);
        game.getSettings().setAllowContentAccess(false);
        game.getSettings().setBlockNetworkLoads(true);
        game.setWebViewClient(new WebViewClient(){
            @Override public boolean shouldOverrideUrlLoading(WebView v,WebResourceRequest r){return true;}
            @Override public boolean shouldOverrideUrlLoading(WebView v,String url){return true;}
        });
        setContentView(game);immersive();
        game.loadUrl("file:///android_asset/index.html");
    }
    @Override public void onWindowFocusChanged(boolean hasFocus){super.onWindowFocusChanged(hasFocus);if(hasFocus)immersive();}
    @Override protected void onPause(){if(game!=null)game.onPause();super.onPause();}
    @Override protected void onResume(){super.onResume();if(game!=null)game.onResume();immersive();}
    @Override public void onBackPressed(){
        if(game==null){super.onBackPressed();return;}
        if(backPending||(exitDialog!=null&&exitDialog.isShowing()))return;
        backPending=true;
        game.evaluateJavascript("window.lutoBack ? window.lutoBack() : false",result->{
            backPending=false;
            if(!"true".equals(result)&&!isFinishing()&&!isDestroyed()){
                exitDialog=new AlertDialog.Builder(this).setTitle("Luto ni Inay")
                    .setMessage("Exit the kitchen? Completed recipes and memories are saved.")
                    .setNegativeButton("Stay",null).setPositiveButton("Exit",(d,which)->finish()).create();
                exitDialog.setOnDismissListener(d->exitDialog=null);
                exitDialog.show();
            }
        });
    }
    @Override protected void onDestroy(){if(exitDialog!=null){exitDialog.dismiss();exitDialog=null;}if(game!=null){game.destroy();game=null;}super.onDestroy();}
}
