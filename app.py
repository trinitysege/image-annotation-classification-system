import csv,io
from pathlib import Path
import pandas as pd
import streamlit as st
from PIL import Image,ImageDraw
ROOT=Path(__file__).parent;IMG=ROOT/"data/images";FILES=sorted(p.name for p in IMG.glob("*.png"))
st.set_page_config(page_title="Image Annotation QA Studio",page_icon="🖼️",layout="wide")
st.title("🖼️ Image Annotation QA Studio")
st.caption("Visual annotation workflow with class labels, normalized bounding boxes, review status and CSV export")
with st.sidebar:
 st.header("Annotator workflow")
 st.markdown("1. Select image\n2. Assign image class\n3. Draw a normalized box\n4. Check boundaries\n5. Export annotation")
 st.info("Manual annotation demo; this does not automatically detect objects.")
if not FILES: st.error("No demo images found.");st.stop()
name=st.selectbox("Choose demo image",FILES);image=Image.open(IMG/name).convert("RGB");w,h=image.size
a,b=st.columns([1.1,1])
with a: st.image(image,caption=f"{name} · {w} × {h}px",use_container_width=True)
with b:
 label=st.selectbox("Image-level class",["apple","banana","orange","mixed","no_object"],index=4 if "no_object" in name else 0)
 reviewer=st.text_input("Annotator / reviewer","demo-reviewer");reviewed=st.checkbox("Mark reviewed",True)
 st.subheader("Bounding box (normalized 0–1)")
 x=st.slider("X / left",0.,1.,0.15,0.01);y=st.slider("Y / top",0.,1.,0.15,0.01)
 bw=st.slider("Width",0.01,1.,0.55,0.01);bh=st.slider("Height",0.01,1.,0.55,0.01)
 category=st.selectbox("Object category",["apple","banana","orange"])
 valid=x+bw<=1 and y+bh<=1 and bw>0 and bh>0
 if valid: st.success("Box is within image boundaries.")
 else: st.error("Box extends beyond image; adjust coordinates.")
 if label=="no_object":st.warning("No-object label means no box should be exported.")
 preview=image.copy();d=ImageDraw.Draw(preview);d.rectangle((int(x*w),int(y*h),int((x+bw)*w),int((y+bh)*h)),outline="red",width=max(2,w//100));d.text((int(x*w)+3,int(y*h)+3),category,fill="red",stroke_width=1,stroke_fill="white")
 st.image(preview,caption="Red overlay = proposed bounding box",use_container_width=True)
image_row={"image_id":Path(name).stem,"file_name":name,"image_width":w,"image_height":h,"image_label":label,"split":"unassigned","reviewed":"yes" if reviewed else "no","annotator":reviewer}
object_row={"image_id":Path(name).stem,"object_id":"obj-001","file_name":name,"image_width":w,"image_height":h,"category":category,"bbox_x":x,"bbox_y":y,"bbox_width":bw,"bbox_height":bh,"reviewed":"yes" if reviewed else "no","annotator":reviewer}
st.header("Annotation record preview");st.dataframe(pd.DataFrame([image_row]),use_container_width=True,hide_index=True);st.dataframe(pd.DataFrame([object_row]) if label!="no_object" else pd.DataFrame(),use_container_width=True,hide_index=True)
if valid and reviewed:
 out=io.StringIO();wr=csv.DictWriter(out,fieldnames=list(object_row));wr.writeheader()
 if label!="no_object":wr.writerow(object_row)
 st.download_button("Download object annotations CSV",out.getvalue().encode(),"object_annotations_demo.csv","text/csv",use_container_width=True)
else:st.button("Export unavailable: fix box / mark reviewed",disabled=True)
st.caption("Portfolio demo: image preview, manual classification, box overlay, coordinate checks and export.")
