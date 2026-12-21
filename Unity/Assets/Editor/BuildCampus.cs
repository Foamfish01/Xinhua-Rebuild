using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;
using System;
using System.Linq;
using System.IO;
using System.Collections.Generic;
using UnityEngine.Rendering;
public static class BuildCampus {
    static readonly string path="Assets/XinhuaCampus.unity";
    static readonly Dictionary<string,Material> mats=new Dictionary<string,Material>();
    static Material Tint(string name, Color c, float gloss=.13f) {
        if(mats.TryGetValue(name,out Material val))return val;
        string file="Assets/Campus/Materials/"+name.Replace('/','_')+".mat";
        val=AssetDatabase.LoadAssetAtPath<Material>(file);
        if(val==null){
            val=new Material(Shader.Find("Standard")) {name=name};
            AssetDatabase.CreateAsset(val,file);
        }
        var surface=Shader.Find("Xinhua/Architectural surfaces");
        if(surface==null||!surface.isSupported)throw new Exception("Missing surface shader");
        bool glass=name.StartsWith("Office glazing")||name.StartsWith("Steel window_")||name.Contains("panes")||name=="Platinum glass";
        bool brick=name.StartsWith("Clay_")||name.StartsWith("RedClay_");
        bool patches=name.Contains("patched stone");
        var tile=new Vector4(1,1,.005f,0);
        if(name=="Apricot paving")tile=new Vector4(.427f,.427f,.008f,.36f);
        if(name=="Arc stone courses")tile=new Vector4(.77f,.483f,.012f,.67f);
        if(name=="Gate sandstone")tile=new Vector4(.68f,.805f,.006f,.52f);
        if(name=="Wall ceramic strips")tile=new Vector4(.235f,.067f,.006f,.49f);
        if(name=="Fine cream ceramic")tile=new Vector4(.194f,.048f,.005f,.49f);
        if(name=="Gym offwhite tile")tile=new Vector4(.204f,.071f,.005f,.39f);
        if(patches)tile=new Vector4(1.318f,2.441f,.009f,.39f);
        val.shader=surface;
        val.SetVector("_Tile",tile);
        val.SetFloat("_Grain",glass?.037f:patches?.54f:brick?.43f:tile.w>0?.27f:.11f);
        val.SetFloat("_Sky",glass?.073f:brick?.256f:.17f);
        val.SetFloat("_Glass",glass?.92f:0);
        val.color=c;
        val.SetFloat("_Glossiness",gloss);
        val.SetFloat("_Metallic",0f);
        EditorUtility.SetDirty(val);mats[name]=val;
        return val;
    }
    static GameObject Load(string filename){
        var asset=AssetDatabase.LoadAssetAtPath<GameObject>("Assets/Campus/"+filename+".fbx");
        if(!asset)throw new Exception("FBX not imported: "+filename);
        var go=(GameObject)PrefabUtility.InstantiatePrefab(asset);
        foreach(var r in go.GetComponentsInChildren<MeshRenderer>()) {
            r.sharedMaterials=r.sharedMaterials.Select(m=>{
                var col=m.color;
                bool glass=m.name.StartsWith("Steel window_")||m.name.Contains("panes")||m.name.Contains("Office glazing");
                var adjusted=Color.Lerp(col,col.gamma,.79f);
                if(glass)adjusted=Color.Lerp(adjusted,new Color(.23f,.42f,.45f),.22f);
                adjusted.a=1f;
                return Tint(m.name,adjusted,glass?.54f:.12f);
            }).ToArray();
        }
        return go;
    }
    static void Go(CampusView viewer,int n,string file){
        var cam=viewer.GetComponent<Camera>();
        var size=CampusView.CaptureSize(n);
        var rt=RenderTexture.GetTemporary(size.x,size.y,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.Default,4);
        var old=RenderTexture.active;
        cam.targetTexture=rt;cam.aspect=(float)size.x/size.y;
        viewer.Switch(n);
        cam.Render();
        RenderTexture.active=rt;
        var im=new Texture2D(size.x,size.y,TextureFormat.RGB24,false);
        im.ReadPixels(new Rect(0,0,size.x,size.y),0,0);im.Apply();
        File.WriteAllBytes(file,im.EncodeToPNG());
        cam.targetTexture=null;cam.ResetAspect();
        RenderTexture.active=old;
        RenderTexture.ReleaseTemporary(rt);
        UnityEngine.Object.DestroyImmediate(im);
    }
    public static void Create() {
        var scene=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
        if(!AssetDatabase.IsValidFolder("Assets/Campus/Materials"))AssetDatabase.CreateFolder("Assets/Campus","Materials");
        var mod=Load("Campus");
        var detail=Load("Shenggong");
        var parts=mod.GetComponentsInChildren<MeshRenderer>();
        foreach(var key in new[]{"Grandstand","Lab | courtyard","Gym | concave","Fan | radial","Xinhua | west","Shenggong | stepped","Portal | stone","Fan | opposing","Gate roof | laminated","Arcade | split","Court | arc wall","Street | courtyard","Lab | split","Gym | three","Shenggong | rear"}) {
            if(!parts.Any(o=>o.name.Replace("_"," ").StartsWith(key.Split('|')[0].Trim()) && o.name.Contains(key.Split('|').Last().Trim())))
                throw new Exception("Missing building: "+key);
        }
        var cam=new GameObject("Campus viewer",typeof(Camera),typeof(CampusView));
        cam.tag="MainCamera";
        var c=cam.GetComponent<Camera>();c.clearFlags=CameraClearFlags.SolidColor;c.backgroundColor=new Color(.76f,.842f,.91f);
        c.farClipPlane=1300;c.nearClipPlane=.065f;
        var v=cam.GetComponent<CampusView>();
        v.campus=mod.transform;v.solo=detail.transform;
        var rend=detail.GetComponentsInChildren<Renderer>();
        var side=rend.First(x=>x.name.Contains("East end"));
        var frame=rend.First(x=>x.name.Contains("Casement"));
        v.signX=Mathf.Sign(side.bounds.center.x);
        v.signY=Mathf.Sign(side.bounds.center.z-frame.bounds.center.z);
        Debug.Log("XH axes = "+v.signX+" , "+v.signY);
        if(Mathf.Abs(side.bounds.center.x)<14 || Mathf.Abs(side.bounds.center.x)>26 || frame.bounds.size.y<11)throw new Exception("Unexpected axes/scale");
        var sun=new GameObject("Afternoon",typeof(Light)).GetComponent<Light>();
        sun.type=LightType.Directional;sun.intensity=.83f;sun.color=new Color(1,.962f,.901f);
        sun.transform.rotation=Quaternion.LookRotation(new Vector3(-.42f*v.signX,-1,.83f*v.signY));
        sun.shadows=LightShadows.Soft;sun.shadowStrength=.63f;sun.shadowBias=.07f;
        RenderSettings.sun=sun;RenderSettings.ambientMode=AmbientMode.Trilight;
        RenderSettings.ambientSkyColor=new Color(.77f,.85f,.95f);
        RenderSettings.ambientEquatorColor=new Color(.81f,.835f,.86f);
        RenderSettings.ambientGroundColor=new Color(.40f,.375f,.337f);
        QualitySettings.shadowDistance=430;QualitySettings.shadows=ShadowQuality.All;
        // Soft light bounced by the paving under the covered entrance.
        var fill=new GameObject("Arcade light",typeof(Light)).GetComponent<Light>();
        fill.type=LightType.Point;fill.intensity=1.85f;fill.range=10.2f;
        fill.color=new Color(1,.92f,.84f);
        fill.transform.position=new Vector3(-17.79f*v.signX,3.91f,-45.956f*v.signY);
        fill.transform.SetParent(mod.transform,true);
        var plane=GameObject.CreatePrimitive(PrimitiveType.Plane);
        plane.name="Exhibition floor";
        plane.transform.localScale=Vector3.one*190;
        plane.transform.position=Vector3.down*1.04f;
        plane.GetComponent<Renderer>().sharedMaterial=Tint("Backdrop",new Color(.647f,.68f,.716f));
        QualitySettings.pixelLightCount=5;QualitySettings.antiAliasing=4;
        var floor=GameObject.CreatePrimitive(PrimitiveType.Plane);floor.name="Detail courtyard";
        floor.transform.localScale=Vector3.one*10;floor.transform.SetParent(detail.transform,true);
        floor.GetComponent<Renderer>().sharedMaterial=Tint("Detail court",new Color(.56f,.54f,.5f));
        foreach(var a in new[]{new Vector3(-5.87f,10.41f,-68.23f),new Vector3(-16.46f,9.67f,33.91f)}){
            var l = new GameObject("Paving bounce",typeof(Light)).GetComponent<Light>();
            l.transform.position=new Vector3(a.x*v.signX,a.y,a.z*v.signY);
            l.type=LightType.Point;l.range=a.z>0?26f:21f;l.intensity=a.z>0?1.05f:1.12f;
            l.color=new Color(.99f,.954f,.926f);l.transform.SetParent(mod.transform,true);
        }
        foreach(var m in mats.Values)
            if(m.shader==null||!m.shader.isSupported||ShaderUtil.ShaderHasError(m.shader))throw new Exception("Material failed "+m.name);
        var tmp=Environment.GetEnvironmentVariable("TEMP");
        if(SystemInfo.graphicsDeviceType!=GraphicsDeviceType.Null && tmp!=null) {
            tmp=Path.Combine(tmp,"unity5");
            Directory.CreateDirectory(tmp);
            for (var n=1;n<=CampusView.Count;n++)Go(v,n,Path.Combine(tmp,"unity_view_"+n+".png"));
        }
        v.Switch(14);
        EditorSceneManager.SaveScene(scene,path);
        EditorBuildSettings.scenes=new[]{new EditorBuildSettingsScene(path,true)};
        AssetDatabase.SaveAssets();
        var reload=EditorSceneManager.OpenScene(path,OpenSceneMode.Single);
        var loaded=UnityEngine.Object.FindObjectOfType<CampusView>();
        if(loaded==null||!loaded.campus||!loaded.solo)throw new Exception("Missing scene references");
        for(int n=1;n<=CampusView.Count;n++){
            loaded.Switch(n);
            if(loaded.campus.gameObject.activeSelf==loaded.solo.gameObject.activeSelf) throw new Exception("Invalid mode");
        }
        loaded.Switch(11);
        for(int i=0;i<=552;i++){
            loaded.Walk(i/24f);
            if(Mathf.Abs(loaded.transform.position.y-1.68f)>.01f)throw new Exception("Bad walk height");
        }
        loaded.Switch(14);
        Debug.Log("XH OK | "+reload.name+" | 32 views | "+loaded.campus.GetComponentsInChildren<Renderer>(true).Length+" renderers.");
    }
}
