using UnityEngine;

[DefaultExecutionOrder(-10000)]
public sealed class MobileInput : MonoBehaviour
{
    private static MobileInput instance;
    private static Vector2 move, lookDelta;
    private static bool jumpDown, dashDown, pauseDown, superDown, fireDown, fireUp, fireHeld, anyTapDown, interactDown;
    private int moveId=-1, lookId=-1, jumpId=-1, dashId=-1, pauseId=-1, superId=-1, fireId=-1, interactId=-1;
    private Vector2 moveOrigin, lastLook;
    private bool showGameplayControls;
    private float nextSceneCheck;

    public static Vector2 Move { get { Ensure(); return Application.isMobilePlatform ? move : new Vector2(Input.GetAxisRaw("Horizontal"), Input.GetAxisRaw("Vertical")); } }
    public static Vector2 LookDelta { get { Ensure(); return lookDelta; } }
    public static bool JumpDown { get { Ensure(); return jumpDown || Input.GetButtonDown("Jump"); } }
    public static bool DashDown { get { Ensure(); return dashDown; } }
    public static bool PauseDown { get { Ensure(); return pauseDown; } }
    public static bool InteractDown { get { Ensure(); return interactDown; } }
    public static bool SuperDown { get { Ensure(); return superDown || Input.GetMouseButtonDown(1); } }
    public static bool FireDown { get { Ensure(); return fireDown || Input.GetMouseButtonDown(0); } }
    public static bool FireHeld { get { Ensure(); return fireHeld || Input.GetMouseButton(0); } }
    public static bool FireUp { get { Ensure(); return fireUp || Input.GetMouseButtonUp(0); } }
    public static bool AnyTapDown { get { Ensure(); return anyTapDown || Input.GetMouseButtonDown(0); } }

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
    private static void Install() { Ensure(); }
    private static void Ensure()
    {
        if (instance != null) return;
        var go = new GameObject("Cuphead Mobile Input");
        DontDestroyOnLoad(go);
        instance = go.AddComponent<MobileInput>();
    }

    private void Update()
    {
        jumpDown=dashDown=pauseDown=superDown=fireDown=fireUp=anyTapDown=interactDown=false;
        lookDelta=Vector2.zero;
        if (Time.unscaledTime >= nextSceneCheck)
        {
            showGameplayControls = FindObjectOfType<PlayerMovement>() != null;
            nextSceneCheck = Time.unscaledTime + 0.5f;
        }
        if (!Application.isMobilePlatform) return;
        for (int i=0;i<Input.touchCount;i++)
        {
            Touch t=Input.GetTouch(i); Vector2 p=t.position;
            bool began=t.phase==TouchPhase.Began;
            bool ended=t.phase==TouchPhase.Ended || t.phase==TouchPhase.Canceled;
            if (began)
            {
                anyTapDown=true;
                if (p.x>Screen.width*.88f && p.y>Screen.height*.84f) { pauseId=t.fingerId; pauseDown=true; continue; }
                if (p.x>.70f*Screen.width && p.x<.84f*Screen.width && p.y>Screen.height*.84f) { interactId=t.fingerId; interactDown=true; continue; }
                if (p.x>Screen.width*.79f && p.y<Screen.height*.34f) { fireId=t.fingerId; fireDown=true; continue; }
                if (p.x>Screen.width*.80f && p.y>=Screen.height*.34f && p.y<Screen.height*.55f) { superId=t.fingerId; superDown=true; continue; }
                if (p.x>=Screen.width*.62f && p.x<=Screen.width*.79f && p.y>=Screen.height*.34f && p.y<Screen.height*.55f) { dashId=t.fingerId; dashDown=true; continue; }
                if (p.x>=Screen.width*.34f && p.x<Screen.width*.49f && p.y<Screen.height*.31f) { jumpId=t.fingerId; jumpDown=true; continue; }
                if (p.x<Screen.width*.34f && p.y<Screen.height*.58f && moveId<0) { moveId=t.fingerId; moveOrigin=p; move=Vector2.zero; continue; }
                if (p.x>Screen.width*.48f && lookId<0) { lookId=t.fingerId; lastLook=p; continue; }
            }
            if (t.fingerId==moveId)
            {
                move=Vector2.ClampMagnitude((p-moveOrigin)/Mathf.Max(70f,Screen.height*.16f),1f);
                if (ended) { moveId=-1; move=Vector2.zero; }
            }
            if (t.fingerId==lookId)
            {
                if (!began) lookDelta+=p-lastLook;
                lastLook=p;
                if (ended) lookId=-1;
            }
            if (t.fingerId==jumpId && ended) jumpId=-1;
            if (t.fingerId==dashId && ended) dashId=-1;
            if (t.fingerId==pauseId && ended) pauseId=-1;
            if (t.fingerId==interactId && ended) interactId=-1;
            if (t.fingerId==superId && ended) superId=-1;
            if (t.fingerId==fireId && ended) { fireId=-1; fireUp=true; }
        }
        fireHeld=fireId>=0;
    }

    private void OnGUI()
    {
        if (!Application.isMobilePlatform || !showGameplayControls) return;
        Color old=GUI.color; GUI.color=new Color(1f,1f,1f,.58f);
        Zone(.17f,.24f,.12f,"MOVE"); Zone(.415f,.18f,.07f,"JUMP");
        Zone(.87f,.20f,.085f,"FIRE"); Zone(.89f,.45f,.07f,"SUPER");
        Zone(.70f,.45f,.07f,"DASH"); Zone(.95f,.92f,.07f,"II");
        if (LookAtPlayer.inRange) Zone(.77f,.92f,.055f,"USE");
        GUI.color=old;
    }
    private static void Zone(float x,float y,float r,string label)
    {
        float radius=Screen.height*r;
        GUI.Box(new Rect(Screen.width*x-radius,Screen.height-(Screen.height*y)-radius,radius*2,radius*2),label);
    }
}
