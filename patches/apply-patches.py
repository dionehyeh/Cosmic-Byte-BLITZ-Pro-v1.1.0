#!/usr/bin/env python3
"""
Applies the Cosmic Byte BLITZ Pro gyro enhancements cleanly onto stock v0.0.9 renderer.js:
  - 0% - 400% fractional (1-unit / 0.01x) gyro sensitivity slider
  - Driving Mode (Roll -> Left Stick X-axis, Always On)
  - 900° Mode (Wide progressive steering wheel curve -> Left Stick X-axis)
  - Aim Mode (Yaw + Pitch -> Right Stick)
  - Live stick output readout & MotionSensitiveEditor drag/rounding fix
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(ROOT, "app", "dist", "electron")


def replace_once(text: str, target: str, replacement: str, label: str) -> str:
    cnt = text.count(target)
    if cnt != 1:
        raise RuntimeError(f"[{label}] Expected 1 match, found {cnt}")
    return text.replace(target, replacement, 1)


def patch_renderer(ren_src: str) -> str:
    # 1. Motion page CSS
    old_css = '.left-side-part[data-v-83685794]{grid-area:left;grid-template-rows:50px 50px 260px 50px 50px}'
    new_css = (
        '.left-side-part[data-v-83685794]{grid-area:left;grid-template-rows:38px 44px 260px 38px 42px 38px 54px}'
        '.sens-header[data-v-83685794]{display:flex;justify-content:space-between;align-items:center;padding-right:10px;box-sizing:border-box}'
        '.sens-badge[data-v-83685794]{color:var(--theme-color);font-size:15px;font-weight:600}'
        '.sens-row[data-v-83685794]{display:flex;align-items:center;gap:6px;padding:0 10px 0 20px;box-sizing:border-box}'
        '.sens-btn[data-v-83685794]{min-width:28px;height:28px;border-radius:4px;border:1px solid #555;background:#2b2b2b;color:#f2f2f2;font-size:15px;line-height:1;cursor:pointer;display:flex;align-items:center;justify-content:center}'
        '.sens-btn[data-v-83685794]:hover,.sens-reset[data-v-83685794]:hover,.mode-pill[data-v-83685794]:hover{border-color:var(--theme-color);color:#fff}'
        '.sens-reset[data-v-83685794]{padding:0 8px;height:28px;border-radius:4px;border:1px solid #555;background:#2b2b2b;color:#ccc;font-size:12px;cursor:pointer;white-space:nowrap}'
        '.sens-slider[data-v-83685794]{-webkit-appearance:none;flex:1;height:6px;border-radius:3px;background:#444;outline:none;cursor:pointer}'
        '.sens-slider[data-v-83685794]::-webkit-slider-thumb{-webkit-appearance:none;width:15px;height:15px;border-radius:50%;background:var(--theme-color);border:2px solid #fff;cursor:pointer}'
        '.mode-bar[data-v-83685794]{display:flex;gap:8px;margin-top:10px;align-items:center;justify-content:center}'
        '.mode-pill[data-v-83685794]{padding:6px 12px;border-radius:8px;border:1px solid #555;background:#252528;color:#d4d4d8;font-size:13px;cursor:pointer;transition:all .15s}'
        '.mode-pill-active[data-v-83685794]{background:var(--theme-color)!important;border-color:var(--theme-color)!important;color:#fff!important;font-weight:700}'
        '.stick-map-hint[data-v-83685794]{margin-top:6px;font-size:13px;color:#bbb;text-align:center}'
    )
    ren_src = replace_once(ren_src, old_css, new_css, "motion:css")

    # 2. MotionSensitiveEditor drag + rounding fix
    old_drag = 'if(this.isCustom){var s=this.$refs.svg.offsetLeft,c=this.$refs.svg.offsetTop;document.onmousemove=function(e){var l=e.clientX-s,u=e.clientY-c;'
    new_drag = 'if(this.isCustom){var rect=this.$refs.svg.getBoundingClientRect(),s=rect.left,c=rect.top;document.onmousemove=function(e){var l=e.clientX-s,u=e.clientY-c;'
    ren_src = replace_once(ren_src, old_drag, new_drag, "motion:drag")

    old_conv = 'convertXPixelToVal:function(t){return t},convertYPixelToVal:function(t){return 127-t/255*127}'
    new_conv = 'convertXPixelToVal:function(t){return Math.round(t)},convertYPixelToVal:function(t){return Math.round(127-t/255*127)}'
    ren_src = replace_once(ren_src, old_conv, new_conv, "motion:round")

    # 3. Motion lifecycle, live stick telemetry, computed & methods
    old_mounted_end = 'l.a.on("RequireSync",(function(){return t.syncModel(),!0}),this)}'
    new_mounted_end = (
        'l.a.on("RequireSync",(function(){return t.syncModel(),!0}),this),'
        'this._onLsLive=function(e){t.liveStick.lx=e.x||0,t.liveStick.ly=e.y||0},'
        'this._onRsLive=function(e){t.liveStick.rx=e.x||0,t.liveStick.ry=e.y||0},'
        'p.EventBus.$on("onGamepadLSMoving",this._onLsLive),'
        'p.EventBus.$on("onGamepadRSMoving",this._onRsLive)}'
    )
    ren_src = replace_once(ren_src, old_mounted_end, new_mounted_end, "motion:mounted")

    old_destroyed = 'destroyed:function(){l.a.off("ResetPageSetting",this),l.a.off("RequireSync",this)}'
    new_destroyed = (
        'destroyed:function(){l.a.off("ResetPageSetting",this),l.a.off("RequireSync",this),'
        'this._onLsLive&&p.EventBus.$off("onGamepadLSMoving",this._onLsLive),'
        'this._onRsLive&&p.EventBus.$off("onGamepadRSMoving",this._onRsLive)}'
    )
    ren_src = replace_once(ren_src, old_destroyed, new_destroyed, "motion:destroyed")

    old_reset = 't.model.ReversVertical=!1,Object(u.requestToSave)(t.saveProfileAsync),!1})'
    new_reset = 't.model.ReversVertical=!1,t.sensitivityValue=100,Object(u.requestToSave)(t.saveProfileAsync),!1})'
    ren_src = replace_once(ren_src, old_reset, new_reset, "motion:reset")

    old_comp = 'Point2:function(){return{x:this.model.OriginalData2,y:this.model.TargetData2}},ActivateBehaviorText:'
    new_comp = (
        'Point2:function(){return{x:this.model.OriginalData2,y:this.model.TargetData2}},'
        'gyroSensitivity:function(){'
        'var t=this.model;'
        'if(1==t.ResponseLevel)return Math.max(0,Math.min(400,Math.round(102/127*(255/104)*100)));'
        'if(2==t.ResponseLevel)return 100;'
        'if(3==t.ResponseLevel)return 62;'
        'var e=Math.max(1,t.OriginalData2||255),n=null!=t.TargetData2?t.TargetData2:127;'
        'return Math.max(0,Math.min(400,Math.round(n/127*(255/e)*100)))'
        '},'
        'is900Mode:function(){var t=this.model;return!t.MapSelection&&1==t.ActiveAxis&&1==t.MotionAxis&&2==t.ActivateBehavior&&4==t.ResponseLevel&&128==t.OriginalData1&&22==t.TargetData1&&255==t.OriginalData2&&56==t.TargetData2},'
        'isDrivingMode:function(){var t=this.model;return!t.MapSelection&&1==t.ActiveAxis&&1==t.MotionAxis&&2==t.ActivateBehavior&&!this.is900Mode},'
        'isAimMode:function(){var t=this.model;return!!t.MapSelection&&0==t.ActiveAxis&&0==t.MotionAxis&&0!=t.ActivateBehavior},'
        'liveStickReadout:function(){var t=this.model.MapSelection?this.liveStick.rx:this.liveStick.lx,e=this.model.MapSelection?this.liveStick.ry:this.liveStick.ly;return"X: "+Math.round(100*t)+"%  Y: "+Math.round(100*e)+"%"},'
        'ActivateBehaviorText:'
    )
    ren_src = replace_once(ren_src, old_comp, new_comp, "motion:computed")

    old_data = 'data:function(){return{mappingList:[],highlightKey:"",showDialog:!1,originalKey:"",model:{'
    new_data = 'data:function(){return{sensitivityValue:100,liveStick:{lx:0,ly:0,rx:0,ry:0},mappingList:[],highlightKey:"",showDialog:!1,originalKey:"",model:{'
    ren_src = replace_once(ren_src, old_data, new_data, "motion:data")

    old_sync = 'syncModel:function(){for(var t in this.$store.getters.getCurrentProfile.MotionConfig)this.model[t]=this.$store.getters.getCurrentProfile.MotionConfig[t]},sensitivityChanged:function(t){var e=t.x1,n=t.y1,i=t.x2,r=t.y2;this.model.OriginalData1==e&&this.model.TargetData1==n&&this.model.OriginalData2==i&&this.model.TargetData2==r||(this.model.OriginalData1=e,this.model.TargetData1=n,this.model.OriginalData2=i,this.model.TargetData2=r,Object(u.requestToSave)(this.saveProfileAsync))},'
    new_sync = (
        'syncModel:function(){for(var t in this.$store.getters.getCurrentProfile.MotionConfig)this.model[t]=this.$store.getters.getCurrentProfile.MotionConfig[t];this.sensitivityValue=this.gyroSensitivity},'
        'sensitivityChanged:function(t){var e=Math.round(t.x1),n=Math.round(t.y1),i=Math.round(t.x2),r=Math.round(t.y2);this.model.OriginalData1==e&&this.model.TargetData1==n&&this.model.OriginalData2==i&&this.model.TargetData2==r||(this.model.OriginalData1=e,this.model.TargetData1=n,this.model.OriginalData2=i,this.model.TargetData2=r,this.sensitivityValue=this.gyroSensitivity,Object(u.requestToSave)(this.saveProfileAsync))},'
        'applySensitivity:function(t,e){'
        'var n=Math.max(0,Math.min(400,Math.round(Number(t)||0)));'
        'this.sensitivityValue=n;'
        'var i=n/100,r,o,a,s;'
        '0===n?(r=128,o=0,a=255,s=0):100===n?(r=47,o=24,a=255,s=127):i<1?(a=255,s=Math.max(1,Math.min(127,Math.round(127*i))),r=128,o=Math.max(0,Math.min(s,Math.round(s*(r/255))))):(a=Math.max(2,Math.min(255,Math.round(255/i))),s=127,r=Math.max(1,Math.min(a-1,Math.round(a/2))),o=Math.max(1,Math.min(s-1,Math.round(s*(r/a)))));'
        'this.model.ResponseLevel=4,this.model.OriginalData1=r,this.model.TargetData1=o,this.model.OriginalData2=a,this.model.TargetData2=s;'
        'e&&Object(u.requestToSave)(this.saveProfileAsync)'
        '},'
        'stepSensitivity:function(t){this.applySensitivity(this.sensitivityValue+t,!0)},'
        'setDrivingMode:function(t){'
        '"900"===t?(this.model.MapSelection=!1,this.model.ActiveAxis=1,this.model.MotionAxis=1,this.model.ActivateBehavior=2,0==this.model.AntiDeadzone&&(this.model.AntiDeadzone=4),this.model.ResponseLevel=4,this.model.OriginalData1=128,this.model.TargetData1=22,this.model.OriginalData2=255,this.model.TargetData2=56,this.sensitivityValue=44,Object(u.requestToSave)(this.saveProfileAsync)):'
        '"driving"===t?(this.model.MapSelection=!1,this.model.ActiveAxis=1,this.model.MotionAxis=1,this.model.ActivateBehavior=2,0==this.model.AntiDeadzone&&(this.model.AntiDeadzone=5),this.applySensitivity(100,!0)):'
        '"aim"===t&&(this.model.MapSelection=!0,this.model.ActiveAxis=0,this.model.MotionAxis=0,(0==this.model.ActivateBehavior||2==this.model.ActivateBehavior)&&(this.model.ActivateBehavior=1),this.model.ResponseLevel=2,this.model.OriginalData1=47,this.model.TargetData1=24,this.model.OriginalData2=255,this.model.TargetData2=127,this.sensitivityValue=100,Object(u.requestToSave)(this.saveProfileAsync))'
        '},'
    )
    ren_src = replace_once(ren_src, old_sync, new_sync, "motion:methods")

    old_setlevel = 'setLevel:function(t){this.model.ResponseLevel=t,Object(u.requestToSave)(this.saveProfileAsync)}'
    new_setlevel = 'setLevel:function(t){var e=this;this.model.ResponseLevel=t,this.$nextTick((function(){e.sensitivityValue=e.gyroSensitivity})),Object(u.requestToSave)(this.saveProfileAsync)}'
    ren_src = replace_once(ren_src, old_setlevel, new_setlevel, "motion:setlevel")

    # 4. Motion render template (fractional slider 0-400 + Driving / 900° / Aim pills)
    old_tpl_left = 'n("div",{staticClass:"stretch-row side-row-head"},[n("label",[t._v(t._s(t.$t("AntiDeadzone")))])]),t._v(" "),n("div",{staticClass:"stretch-row"},[n("RangeSlideBar",{attrs:{showMin:!1,showText:!1,initialMax:t.model.AntiDeadzone},on:{Changed:t.changeAntiDeadzone}})],1)])'
    new_tpl_left = (
        'n("div",{staticClass:"stretch-row side-row-head sens-header"},[n("label",[t._v(t._s(t.$t("AntiDeadzone")))]),n("span",{staticClass:"sens-badge"},[t._v(t._s(t.model.AntiDeadzone)+"%")])]),t._v(" "),n("div",{staticClass:"stretch-row"},[n("RangeSlideBar",{attrs:{showMin:!1,showText:!1,initialMax:t.model.AntiDeadzone},on:{Changed:t.changeAntiDeadzone}})],1),t._v(" "),'
        'n("div",{staticClass:"stretch-row side-row-head sens-header"},[n("label",[t._v("Gyro Sensitivity")]),n("span",{staticClass:"sens-badge"},[t._v(t._s(t.sensitivityValue)+"% ("+t._s((t.sensitivityValue/100).toFixed(2))+"x)")])]),t._v(" "),'
        'n("div",{staticClass:"stretch-row sens-row"},['
        'n("button",{staticClass:"sens-btn",attrs:{type:"button",title:"Decrease 1%"},on:{click:function(){return t.stepSensitivity(-1)}}},[t._v("-")]),'
        'n("input",{staticClass:"sens-slider",attrs:{type:"range",min:"0",max:"400",step:"1"},domProps:{value:t.sensitivityValue},on:{input:function(e){return t.applySensitivity(e.target.value,!1)},change:function(e){return t.applySensitivity(e.target.value,!0)}}}),'
        'n("button",{staticClass:"sens-btn",attrs:{type:"button",title:"Increase 1%"},on:{click:function(){return t.stepSensitivity(1)}}},[t._v("+")]),'
        'n("button",{staticClass:"sens-reset",attrs:{type:"button",title:"Reset 100%"},on:{click:function(){return t.applySensitivity(100,!0)}}},[t._v("100%")])'
        '])])'
    )
    ren_src = replace_once(ren_src, old_tpl_left, new_tpl_left, "motion:tpl-left")

    old_tpl_center = 'n("label",{staticClass:"btn-label"},[t._v(t._s(t.$t("Aim")))])],1)],1)'
    new_tpl_center = (
        'n("label",{staticClass:"btn-label"},[t._v(t._s(t.$t("Aim")))])],1),'
        't._v(" "),n("div",{staticClass:"mode-bar"},['
        'n("button",{class:{"mode-pill":!0,"mode-pill-active":t.isDrivingMode},attrs:{type:"button",title:"Roll tilt -> Left Stick X (100% linear)"},on:{click:function(){return t.setDrivingMode("driving")}}},[t._v("Driving Mode")]),'
        'n("button",{class:{"mode-pill":!0,"mode-pill-active":t.is900Mode},attrs:{type:"button",title:"Wide progressive 900-degree steering wheel curve"},on:{click:function(){return t.setDrivingMode("900")}}},[t._v("900° Wheel")]),'
        'n("button",{class:{"mode-pill":!0,"mode-pill-active":t.isAimMode},attrs:{type:"button",title:"Yaw+Pitch -> Right Stick aiming"},on:{click:function(){return t.setDrivingMode("aim")}}},[t._v("Aim Mode")])'
        ']),'
        't._v(" "),n("div",{staticClass:"stick-map-hint"},[t._v(t._s((t.is900Mode?"900° Wheel (Roll -> LS X) · ":t.isDrivingMode?"Driving Mode (Roll -> LS X) · ":t.model.MapSelection?"Gyro -> Right Stick (Aim) · ":"Gyro -> Left Stick (Steer) · ")+t.liveStickReadout))])'
        '],1)'
    )
    ren_src = replace_once(ren_src, old_tpl_center, new_tpl_center, "motion:tpl-center")

    return ren_src


def main():
    ren_orig = os.path.join(DIST, "renderer.js.orig")
    ren_out = os.path.join(DIST, "renderer.js")
    if not os.path.exists(ren_orig):
        with open(ren_out, "rb") as f:
            data = f.read()
        with open(ren_orig, "wb") as f:
            f.write(data)

    with open(ren_orig, "r", encoding="utf-8") as f:
        patched_ren = patch_renderer(f.read())
    with open(ren_out, "w", encoding="utf-8") as f:
        f.write(patched_ren)

    print("Successfully patched renderer.js!")


if __name__ == "__main__":
    main()
