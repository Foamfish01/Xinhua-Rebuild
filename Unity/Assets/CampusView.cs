using UnityEngine;
[RequireComponent(typeof(Camera))]
public class CampusView : MonoBehaviour {
    public Transform campus, solo;
    public float signX = -1f, signY = -1f;
    bool tips = true, lockFrame = true;
    [SerializeField] int current=14;
    bool walking;
    float elapsed;
    public const int Count=32;
    float referenceAspect, horizontalFov;
    public static Vector2Int CaptureSize(int n) {
        if(n==5||n==8||n==9||((n>=14&&n<=23)||n==31||n==32))return new Vector2Int(1920,780);
        if(n==10||n==13)return new Vector2Int(1920,1080);
        if(n==12)return new Vector2Int(1800,906);
        if(n==11)return new Vector2Int(1440,810);
        if(n==24||n==25)return new Vector2Int(1600,942);
        if(n==26)return new Vector2Int(1600,1050);
        if(n==27)return new Vector2Int(1600,968);
        if(n==28)return new Vector2Int(1500,990);
        if(n==29)return new Vector2Int(1600,1080);
        if(n==30)return new Vector2Int(1500,1360);
        return new Vector2Int(1080,700);
    }
    void Frame(Camera c) {
        if(horizontalFov<=0f||c.orthographic)return;
        float a=lockFrame ? Mathf.Min(c.aspect,referenceAspect) : c.aspect;
        c.fieldOfView=Camera.HorizontalToVerticalFieldOfView(horizontalFov,a);
    }
    void Mask() {
        if(!lockFrame||horizontalFov<=0||Event.current.type!=EventType.Repaint)return;
        float w=Screen.width,h=Screen.height;
        float dx=Mathf.Max(0,(w-h*referenceAspect)/2);
        float dy=Mathf.Max(0,(h-w/referenceAspect)/2);
        var previous=GUI.color;
        GUI.color=new Color(.036f,.049f,.05f,1f);
        var white=Texture2D.whiteTexture;
        if(dx>0) {
            GUI.DrawTexture(new Rect(0,0,dx,h),white);
            GUI.DrawTexture(new Rect(w-dx,0,dx,h),white);
        }
        if(dy>0) {
            GUI.DrawTexture(new Rect(0,0,w,dy),white);
            GUI.DrawTexture(new Rect(0,h-dy,w,dy),white);
        }
        GUI.color=previous;
    }
    Vector3 P(float x,float y,float h) { return new Vector3(signX*x,h,signY*y); }
    Vector3 U(float u,float v,float h) { return P(-14.93f+.79615f*u-.6051f*v,-102+.6051f*u+.79615f*v,h); }
    public void Switch(int n) {
        current=n;walking=false;
        bool isolate=n==2||n==3;
        campus.gameObject.SetActive(!isolate);
        solo.gameObject.SetActive(isolate);
        Camera cam=GetComponent<Camera>();
        cam.orthographic=n==4||n==30;
        cam.orthographicSize=n==30?41.48f:129;
        cam.fieldOfView=31;
        QualitySettings.shadowDistance=n==1||n==4||n==7||n==12||n==20||n==23 ? 530f : (n>=24 && n<30 ? 68f : 215f);
        Vector3 pos=P(-151,-276,316), goal=P(0,0,6);
        var up=Vector3.up;
        foreach(Transform piece in campus)if(piece.name.StartsWith("Context")||piece.name.StartsWith("Setting")||piece.name.StartsWith("Seasonal"))piece.gameObject.SetActive(n!=1&&n!=4&&n!=11&&(n<24||n>=31));
        float hf=0;
        switch (n) {
            case 2: pos=P(30,-28.8f,3.2f);goal=P(7,0,7.15f);cam.fieldOfView=44; break;
            case 3: pos=P(18.75f,-5.42f,2.49f);goal=P(8.05f,-1.78f,3.27f);cam.fieldOfView=45;break;
            case 4: pos=P(0,0,325);goal=P(0,0,0);break;
            case 6: pos=P(72,16,6.1f);goal=P(89,33,1.87f);cam.fieldOfView=49;break;
            case 7: pos=P(90,151,70);goal=P(10,10,11.25f);cam.fieldOfView=42;break;
            case 5: pos=P(-83.70013428f,-85.24073792f,30.96204948f);goal=pos+P(0.52750301f,0.72659987f,-0.44021964f);up=P(0.25640208f,0.35785103f,0.89788681f);hf=65.795216f;break;
            case 8: pos=P(72.62491608f,10.95744324f,27.61201668f);goal=pos+P(-0.42241591f,-0.82924795f,-0.36594090f);up=P(-0.16513950f,-0.32656196f,0.93063760f);hf=90.064440f;break;
            case 9: pos=P(-39.04652786f,41.79049683f,82.15925598f);goal=pos+P(-0.08194612f,-0.62218380f,-0.77857059f);up=P(-0.08763520f,-0.77367365f,0.62749434f);hf=53.995116f;break;
            case 10: pos=P(-84.74790192f,-77.31844330f,5.81339741f);goal=pos+P(0.81178737f,0.58164418f,0.05187961f);up=P(-0.04059458f,-0.03241740f,0.99864984f);hf=50.194539f;break;
            case 11: pos=P(-56.47585678f,-55.60099030f,1.72000003f);goal=pos+P(0.79557222f,0.60467488f,0.03785756f);up=P(-0.03014010f,-0.02290788f,0.99928319f);hf=73.739795f;break;
            case 12: pos=P(106.03711700f,67.09584045f,49.10081100f);goal=pos+P(-0.78247857f,-0.54046029f,-0.30924118f);up=P(-0.24949951f,-0.18288884f,0.95094788f);hf=31.911488f;break;
            case 13: pos=P(-80.76544952f,-74.00057983f,23.69985771f);goal=pos+P(0.80403948f,0.59455001f,-0.00557017f);up=P(-0.01888099f,0.03489509f,0.99921274f);hf=50.400574f;break;
            case 14: pos=P(-18.32628822f,-59.94766617f,65.52770233f);goal=pos+P(0.24061768f,-0.23716912f,-0.94119823f);up=P(0.66432726f,-0.66673195f,0.33784291f);hf=42.669914f;break;
            case 15: pos=P(-6.65266418f,6.58229065f,35.64443970f);goal=pos+P(-0.57161659f,-0.76907647f,-0.28596514f);up=P(-0.12215246f,-0.26487070f,0.95651579f);hf=82.145663f;break;
            case 16: pos=P(-13.97557068f,50.68646240f,42.36092377f);goal=pos+P(0.25663310f,-0.94155669f,-0.21819817f);up=P(0.05379609f,-0.21149364f,0.97589779f);hf=54.071861f;break;
            case 17: pos=P(-77.62353516f,-89.69071198f,46.53409195f);goal=pos+P(0.85853976f,0.01156208f,-0.51261675f);up=P(0.51168823f,0.04489788f,0.85799730f);hf=69.597715f;break;
            case 18: pos=P(-21.32025528f,-132.65721130f,44.34847641f);goal=pos+P(0.17299932f,0.92360258f,-0.34209597f);up=P(0.06558587f,0.33575928f,0.93966174f);hf=70.900968f;break;
            case 19: pos=P(-40.56135559f,-57.55486298f,59.97766113f);goal=pos+P(0.77728140f,0.49776018f,-0.38479701f);up=P(0.33108735f,0.19645931f,0.92292202f);hf=68.554797f;break;
            case 20: pos=P(86.19340515f,113.48852539f,69.28713226f);goal=pos+P(-0.53919506f,-0.77173346f,-0.33718878f);up=P(-0.20519905f,-0.26792297f,0.94133449f);hf=84.470148f;break;
            case 21: pos=P(64.96010590f,80.49195862f,39.21583557f);goal=pos+P(-0.85800815f,-0.18086299f,-0.48073956f);up=P(-0.47192988f,-0.09184548f,0.87683898f);hf=71.527181f;break;
            case 22: pos=P(-80.33684540f,-73.47027588f,32.38235855f);goal=pos+P(0.67025471f,0.50535774f,-0.54348171f);up=P(0.43049955f,0.33176136f,0.83940738f);hf=72.208177f;break;
            case 23: pos=P(78.82616425f,0.52880859f,38.91824341f);goal=pos+P(-0.95584261f,-0.15534368f,-0.24946594f);up=P(-0.25541133f,0.01924118f,0.96664107f);hf=78.721787f;break;
            case 24: pos=P(-28.91718102f,-35.62217331f,1.67999995f);goal=pos+P(0.75895274f,-0.63505423f,0.14386451f);up=P(-0.11033413f,0.09232220f,0.98959744f);hf=83.974425f;break;
            case 25: pos=P(-15.67693424f,-47.80367279f,1.65999997f);goal=pos+P(0.44197690f,-0.88772142f,0.12886895f);up=P(-0.05743611f,0.11536160f,0.99166167f);hf=83.974425f;break;
            case 26: pos=P(-16.18846512f,-55.37710190f,1.67999995f);goal=pos+P(0.56764460f,-0.78080106f,0.26101631f);up=P(-0.15348522f,0.21112034f,0.96533448f);hf=93.273154f;break;
            case 27: pos=P(-6.90403938f,-72.28601837f,1.71000004f);goal=pos+P(-0.38447523f,0.90765440f,0.16835162f);up=P(0.06566429f,-0.15501764f,0.98572695f);hf=81.202589f;break;
            case 28: pos=P(-20.07557869f,30.87575531f,3.12899995f);goal=pos+P(0.52403224f,-0.83839858f,0.14992778f);up=P(-0.07946520f,0.12713626f,0.98869705f);hf=49.438722f;break;
            case 29: pos=P(-47.80219269f,32.17726135f,3.07900000f);goal=pos+P(0.91941595f,-0.34560531f,0.18769960f);up=P(-0.17569673f,0.06604388f,0.98222637f);hf=82.958923f;break;
            case 30: pos=P(-11.69892025f,-59.97845459f,130.00000000f);goal=pos+P(0.00000000f,0.00000000f,-0.99999994f);up=P(0.79614294f,0.60510856f,0.00000000f);hf=65.470453f;break;
            case 31: pos=P(-95.49085999f,32.41172791f,35.08183289f);goal=pos+P(0.86500263f,0.27609175f,-0.41897959f);up=P(0.38237667f,0.17796522f,0.90670645f);hf=78.450651f;break;
            case 32: pos=P(-100.64165497f,50.63122559f,34.71021652f);goal=pos+P(0.91841614f,-0.00862014f,-0.39552176f);up=P(0.39553118f,0.04066816f,0.91755170f);hf=75.637434f;break;
        }
        var size=CaptureSize(n);
        referenceAspect=(float)size.x/size.y;
        horizontalFov=hf;
        lockFrame=true;
        Frame(cam);
        transform.position=pos;
        transform.rotation=Quaternion.LookRotation(goal-pos,n==4 ? P(0,1,0) : up);
    }
    void Start() { Switch(current); }
    float Ease(float a,float b,float t) {
        var u=Mathf.InverseLerp(a,b,t);return u*u*(3-2*u);
    }
    public void Walk(float time) {
        float t=Mathf.Clamp01(time/23f);
        float d=67.94f*(t-.035f*Mathf.Sin(t*Mathf.PI*2f));
        float arc=Mathf.Clamp((d-30.13f)/6,0,Mathf.PI*.5f);
        float x=-6+Mathf.Min(d,30.13f)+6*Mathf.Sin(arc)-2.82f*Ease(52,67.94f,d);
        float y=56.08f+6*Mathf.Cos(arc)-Mathf.Max(0,d-30.13f-Mathf.PI*3);
        float yaw=-Mathf.PI*.5f*Ease(25.1f,44.1f,d)-.206f*Ease(42.5f,55,d)+.112f*Ease(59,67.94f,d);
        float pitch=Mathf.Deg2Rad*(7f-4.5f*Ease(0,13,d)+3.7f*Ease(21,31,d)-3.6f*Ease(35,44,d)+11.7f*Ease(50,67.94f,d));
        var p=U(x,y,1.68f);
        transform.position=p;
        transform.rotation=Quaternion.LookRotation(U(x+Mathf.Cos(yaw),y+Mathf.Sin(yaw),1.68f+Mathf.Tan(pitch))-p,Vector3.up);
    }
    void Update() {
        for(int n=1;n<=9;n++) if(Input.GetKeyDown((KeyCode)((int)KeyCode.Alpha0+n))) Switch(n);
        if(Input.GetKeyDown(KeyCode.Alpha0)) Switch(10);
        if(Input.GetKeyDown(KeyCode.G)) Switch(11);
        if(Input.GetKeyDown(KeyCode.R)) Switch(12);
        if(Input.GetKeyDown(KeyCode.T)) Switch(13);
        if(Input.GetKeyDown(KeyCode.Y)) Switch(14);
        if(Input.GetKeyDown(KeyCode.I)) Switch(15);
        if(Input.GetKeyDown(KeyCode.U)) Switch(16);
        if(Input.GetKeyDown(KeyCode.O)) Switch(17);
        if(Input.GetKeyDown(KeyCode.K)) Switch(18);
        if(Input.GetKeyDown(KeyCode.L)) Switch(19);
        if(Input.GetKeyDown(KeyCode.M)) Switch(20);
        if(Input.GetKeyDown(KeyCode.N)) Switch(21);
        if(Input.GetKeyDown(KeyCode.V)) Switch(22);
        if(Input.GetKeyDown(KeyCode.B)) Switch(23);
        if(Input.GetKeyDown(KeyCode.Z)) Switch(24);
        if(Input.GetKeyDown(KeyCode.X)) Switch(25);
        if(Input.GetKeyDown(KeyCode.C)) Switch(26);
        if(Input.GetKeyDown(KeyCode.J)) Switch(27);
        if(Input.GetKeyDown(KeyCode.F1)) Switch(28);
        if(Input.GetKeyDown(KeyCode.F2)) Switch(29);
        if(Input.GetKeyDown(KeyCode.F3)) Switch(30);
        if(Input.GetKeyDown(KeyCode.F4)) Switch(31);
        if(Input.GetKeyDown(KeyCode.F5)) Switch(32);
        if(Input.GetKeyDown(KeyCode.LeftBracket))Switch(current==1?Count:current-1);
        if(Input.GetKeyDown(KeyCode.RightBracket))Switch(current==Count?1:current+1);
        if(Input.GetKeyDown(KeyCode.P)){
            if(walking)walking=false;
            else {Switch(11);walking=true;elapsed=0;horizontalFov=83.97442f;}
        }
        if(Input.GetKeyDown(KeyCode.H))tips=!tips;
        Camera cam=GetComponent<Camera>();
        if(Input.GetKeyDown(KeyCode.F))lockFrame=!lockFrame;
        Frame(cam);
        if(walking){
            elapsed=Mathf.Min(23f,elapsed+Time.unscaledDeltaTime);
            Walk(elapsed);
            if(elapsed>=23f)walking=false;
            return;
        }
        float wheel=Input.mouseScrollDelta.y;
        if(cam.orthographic)cam.orthographicSize=Mathf.Clamp(cam.orthographicSize-wheel*7f,5,165);
        else {
            if(Input.GetMouseButton(1)) {
                var a=transform.eulerAngles;
                float pitch=Mathf.Clamp(Mathf.DeltaAngle(0,a.x)-Input.GetAxisRaw("Mouse Y")*2,-88,88);
                transform.rotation=Quaternion.Euler(pitch,a.y+Input.GetAxisRaw("Mouse X")*2,0);
            }
            transform.position+=transform.forward*wheel*(solo.gameObject.activeSelf?.7f:3f);
        }
        float rate=(solo.gameObject.activeSelf||current==11||current>=24 ? 3.5f:12f)*(Input.GetKey(KeyCode.LeftShift)?3:1)*Time.unscaledDeltaTime;
        var move=transform.right*Input.GetAxisRaw("Horizontal")+(cam.orthographic?transform.up:transform.forward)*Input.GetAxisRaw("Vertical");
        if(!cam.orthographic) move+=Vector3.up*((Input.GetKey(KeyCode.E)?1:0)-(Input.GetKey(KeyCode.Q)?1:0));
        var p=transform.position+move*rate;
        p.y=Mathf.Clamp(p.y,0.55f,440f);
        transform.position=p;
    }
    void OnGUI() {
        Mask();
        if(tips) GUI.Box(new Rect(12,12,Mathf.Min(820,Screen.width-24),66),
           "XINHUA      "+current+" / "+Count+"      [  ]  Browse       P   Walk / stop       Z   Turn       X   Passage       C   Yard       J   Back       Y   Atrium\n1   Campus     2   Shenggong     4   Plan     5   Gate     8   Gym     9   Library     G   Entrance     F1 / F2   Brick facade     F3   Courtyard plan\nWASD   Fly       Q / E   Height       RMB   Look       Wheel   Zoom       Shift   Fast       H   Hide       F   Frame");
        GUI.Label(new Rect(15,Screen.height-28,570,23),"Campus v5  /  Footprints © OpenStreetMap contributors  ·  openstreetmap.org/copyright");
    }
}
