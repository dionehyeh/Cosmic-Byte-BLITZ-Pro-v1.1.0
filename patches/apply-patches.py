#!/usr/bin/env python3
"""
Applies Cosmic Byte Blitz Pro patches deterministically onto stock v0.0.9 main.js & renderer.js.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(ROOT, "app", "dist", "electron")


def replace_once(text: str, target: str, replacement: str, label: str) -> str:
    cnt = text.count(target)
    if cnt != 1:
        raise RuntimeError(f"[{label}] Expected 1 match, found {cnt}")
    return text.replace(target, replacement, 1)


def patch_main(main_src: str) -> str:
    # 1. Add SET_KEY_TURBO and APPLY_FULL_PROFILE mutations
    old_mut = 'SET_SHOWQUICKACTION:function(e,t){e.showQuickAction=t}'
    new_mut = (
        'SET_KEY_TURBO:function(e,t){'
        'var n=s.getCurrentProfile(e);if(!n)return;'
        'var r=("L2"==t.key||"R2"==t.key)?n[t.key]:(n.KeyProfiles&&n.KeyProfiles[t.key]);'
        'r&&(null!=t.enabled&&r.key_basic_flag&&(r.key_basic_flag.key_turbo_en=!!t.enabled),'
        'null!=t.speed&&(r.turbo_speed=Math.max(1,Math.min(255,parseInt(t.speed)||12))))'
        '},'
        'APPLY_FULL_PROFILE:function(e,t){'
        'var n=s.getCurrentProfile(e),r=t&&t.profile;if(!n||!r)return;'
        'r.MotorConfig&&l.SET_MOTORS(e,r.MotorConfig);'
        'r.TriggerConfig&&l.SET_TRIGGER(e,r.TriggerConfig);'
        'r.StickConfig&&l.SET_STICK(e,r.StickConfig);'
        'r.MotionConfig&&l.SET_MOTION(e,r.MotionConfig);'
        'l.SET_EXTENDDATA(e,r);'
        'if(r.KeyMappings)for(var o in r.KeyMappings)n.KeyMappings[o]=r.KeyMappings[o];'
        'if(r.KeyProfiles)for(var i in r.KeyProfiles)n.KeyProfiles[i]=JSON.parse(JSON.stringify(r.KeyProfiles[i]));'
        'r.L2&&(n.L2=JSON.parse(JSON.stringify(r.L2)));'
        'r.R2&&(n.R2=JSON.parse(JSON.stringify(r.R2)))'
        '},'
        'SET_SHOWQUICKACTION:function(e,t){e.showQuickAction=t}'
    )
    main_src = replace_once(main_src, old_mut, new_mut, "main:mutations")

    # 2. Add setKeyTurbo and applyFullProfile actions
    old_act = 'setPageTitle:function(e,t){(0,e.commit)("SET_PAGETITLE",t)}'
    new_act = (
        'setKeyTurbo:function(e,t){(0,e.commit)("SET_KEY_TURBO",t)},'
        'applyFullProfile:function(e,t){(0,e.commit)("APPLY_FULL_PROFILE",t)},'
        'setPageTitle:function(e,t){(0,e.commit)("SET_PAGETITLE",t)}'
    )
    main_src = replace_once(main_src, old_act, new_act, "main:actions")
    return main_src


def patch_renderer(ren_src: str) -> str:
    # 1. Vuex mutations + actions mirror main.js
    old_mut = 'SET_SHOWQUICKACTION:function(t,e){t.showQuickAction=e}'
    new_mut = (
        'SET_KEY_TURBO:function(t,e){'
        'var n=l.getCurrentProfile(t);if(!n)return;'
        'var i=("L2"==e.key||"R2"==e.key)?n[e.key]:(n.KeyProfiles&&n.KeyProfiles[e.key]);'
        'i&&(null!=e.enabled&&i.key_basic_flag&&(i.key_basic_flag.key_turbo_en=!!e.enabled),'
        'null!=e.speed&&(i.turbo_speed=Math.max(1,Math.min(255,parseInt(e.speed)||12))))'
        '},'
        'APPLY_FULL_PROFILE:function(t,e){'
        'var n=l.getCurrentProfile(t),i=e&&e.profile;if(!n||!i)return;'
        'i.MotorConfig&&u.SET_MOTORS(t,i.MotorConfig);'
        'i.TriggerConfig&&u.SET_TRIGGER(t,i.TriggerConfig);'
        'i.StickConfig&&u.SET_STICK(t,i.StickConfig);'
        'i.MotionConfig&&u.SET_MOTION(t,i.MotionConfig);'
        'u.SET_EXTENDDATA(t,i);'
        'if(i.KeyMappings)for(var r in i.KeyMappings)n.KeyMappings[r]=i.KeyMappings[r];'
        'if(i.KeyProfiles)for(var o in i.KeyProfiles)n.KeyProfiles[o]=JSON.parse(JSON.stringify(i.KeyProfiles[o]));'
        'i.L2&&(n.L2=JSON.parse(JSON.stringify(i.L2)));'
        'i.R2&&(n.R2=JSON.parse(JSON.stringify(i.R2)))'
        '},'
        'SET_SHOWQUICKACTION:function(t,e){t.showQuickAction=e}'
    )
    ren_src = replace_once(ren_src, old_mut, new_mut, "renderer:mutations")

    old_act = 'setPageTitle:function(t,e){(0,t.commit)("SET_PAGETITLE",e)}'
    new_act = (
        'setKeyTurbo:function(t,e){(0,t.commit)("SET_KEY_TURBO",e)},'
        'applyFullProfile:function(t,e){(0,t.commit)("APPLY_FULL_PROFILE",e)},'
        'setPageTitle:function(t,e){(0,t.commit)("SET_PAGETITLE",e)}'
    )
    ren_src = replace_once(ren_src, old_act, new_act, "renderer:actions")

    # 2. TopMenu button width + Advanced tab + EventBus global + /advanced route
    old_btn_css = 'min-width:100px;border-radius:15px;font-size:20px;font-weight:700;max-width:160px'
    new_btn_css = 'min-width:92px;border-radius:15px;font-size:18px;font-weight:700;max-width:140px'
    ren_src = replace_once(ren_src, old_btn_css, new_btn_css, "renderer:topmenu-css")

    old_menu = '{path:"/motion",text:"Motion",img:"static/common/basic/menu/Motion.png"}'
    new_menu = (
        '{path:"/motion",text:"Motion",img:"static/common/basic/menu/Motion.png"},'
        '{path:"/advanced",text:"Advanced",img:"static/common/basic/menu/Advanced.png"}'
    )
    ren_src = replace_once(ren_src, old_menu, new_menu, "renderer:topmenu-items")

    old_entry = 'name:"EntryPage",components:{AutoFocus:x,LanguageSelector:I,InfoBar:_,ToolBar:A,TopMenu:B,Loader:M.a,ContentDialog:C.a},created:function(){var t=this;'
    new_entry = 'name:"EntryPage",components:{AutoFocus:x,LanguageSelector:I,InfoBar:_,ToolBar:A,TopMenu:B,Loader:M.a,ContentDialog:C.a},created:function(){var t=this;window.__blitzEventBus=m.EventBus;'
    ren_src = replace_once(ren_src, old_entry, new_entry, "renderer:eventbus")

    old_route = '{path:"/motion",component:n(481).default,meta:{name:"byProfileIndex"}}'
    new_route = (
        '{path:"/motion",component:n(481).default,meta:{name:"byProfileIndex"}},'
        '{path:"/advanced",component:window.BlitzProAddons.createAdvancedComponent(),meta:{name:"byProfileIndex"}}'
    )
    ren_src = replace_once(ren_src, old_route, new_route, "renderer:route")

    # 3. Triggers Quick Trigger (Hair Trigger) UI exposure
    old_trig_l = 'n("div",{staticClass:"stretch-row"},[n("RangeSlideBar",{attrs:{min:0,max:100,initialMin:t.model.LeftTriggerCenterDeadzone,MinText:t.$t("TriggerSliderMinText"),MaxText:t.$t("TriggerSliderMaxText"),initialMax:t.model.LeftTriggerEdgeDeadzone},on:{Changed:t.changeLeft}})],1)])'
    new_trig_l = (
        'n("div",{staticClass:"stretch-row"},[n("RangeSlideBar",{attrs:{min:0,max:100,initialMin:t.model.LeftTriggerCenterDeadzone,MinText:t.$t("TriggerSliderMinText"),MaxText:t.$t("TriggerSliderMaxText"),initialMax:t.model.LeftTriggerEdgeDeadzone},on:{Changed:t.changeLeft}})],1),'
        't._v(" "),n("div",[n("StandBtn",{attrs:{Enabled:!0},on:{tap:function(){return t.setLeftQuickTrigger()}}},[n("SwitcherClickable",{attrs:{Enabled:!1},model:{value:t.model.EnableQuickTrigger_Left,callback:function(e){t.$set(t.model,"EnableQuickTrigger_Left",e)},expression:"model.EnableQuickTrigger_Left"}}),t._v(" "),n("label",{staticClass:"btn-label"},[t._v("Hair Trigger (Quick)")])])],1)])'
    )
    ren_src = replace_once(ren_src, old_trig_l, new_trig_l, "renderer:triggers-left")

    old_trig_r = 'n("div",{staticClass:"stretch-row"},[n("RangeSlideBar",{attrs:{min:0,max:100,initialMin:t.model.RightTriggerCenterDeadzone,MinText:t.$t("TriggerSliderMinText"),MaxText:t.$t("TriggerSliderMaxText"),initialMax:t.model.RightTriggerEdgeDeadzone},on:{Changed:t.changeRight}})],1)])'
    new_trig_r = (
        'n("div",{staticClass:"stretch-row"},[n("RangeSlideBar",{attrs:{min:0,max:100,initialMin:t.model.RightTriggerCenterDeadzone,MinText:t.$t("TriggerSliderMinText"),MaxText:t.$t("TriggerSliderMaxText"),initialMax:t.model.RightTriggerEdgeDeadzone},on:{Changed:t.changeRight}})],1),'
        't._v(" "),n("div",[n("StandBtn",{attrs:{Enabled:!0},on:{tap:function(){return t.setRightQuickTrigger()}}},[n("SwitcherClickable",{attrs:{Enabled:!1},model:{value:t.model.EnableQuickTrigger_Right,callback:function(e){t.$set(t.model,"EnableQuickTrigger_Right",e)},expression:"model.EnableQuickTrigger_Right"}}),t._v(" "),n("label",{staticClass:"btn-label"},[t._v("Hair Trigger (Quick)")])])],1)])'
    )
    ren_src = replace_once(ren_src, old_trig_r, new_trig_r, "renderer:triggers-right")

    # 4. Motion CSS + Driving Mode + 1-unit Fractional Sensitivity UI
    old_css = '.left-side-part[data-v-83685794]{grid-area:left;grid-template-rows:50px 50px 260px 50px 50px}'
    new_css = (
        '.left-side-part[data-v-83685794]{grid-area:left;grid-template-rows:38px 44px 260px 38px 42px 38px 54px}'
        '.sens-header[data-v-83685794]{display:flex;justify-content:space-between;align-items:center;padding-right:10px;box-sizing:border-box}'
        '.sens-badge[data-v-83685794]{color:var(--theme-color);font-size:15px;font-weight:600}'
        '.sens-row[data-v-83685794]{display:flex;align-items:center;gap:6px;padding:0 8px 0 20px;box-sizing:border-box}'
        '.sens-btn[data-v-83685794]{min-width:26px;height:28px;border-radius:4px;border:1px solid #555;background:#2b2b2b;color:#f2f2f2;font-size:15px;line-height:1;cursor:pointer;display:flex;align-items:center;justify-content:center}'
        '.sens-btn[data-v-83685794]:hover,.sens-reset[data-v-83685794]:hover,.mode-pill[data-v-83685794]:hover{border-color:var(--theme-color);color:#fff}'
        '.sens-reset[data-v-83685794]{padding:0 7px;height:28px;border-radius:4px;border:1px solid #555;background:#2b2b2b;color:#ccc;font-size:12px;cursor:pointer;white-space:nowrap}'
        '.sens-num[data-v-83685794]{width:48px;height:26px;border-radius:4px;border:1px solid #555;background:#1e1e1e;color:#fff;font-size:12px;text-align:center;outline:none}'
        '.sens-num[data-v-83685794]:focus{border-color:var(--theme-color)}'
        '.sens-slider[data-v-83685794]{-webkit-appearance:none;flex:1;height:6px;border-radius:3px;background:#444;outline:none;cursor:pointer}'
        '.sens-slider[data-v-83685794]::-webkit-slider-thumb{-webkit-appearance:none;width:15px;height:15px;border-radius:50%;background:var(--theme-color);border:2px solid #fff;cursor:pointer}'
        '.mode-bar[data-v-83685794]{display:flex;gap:8px;margin-top:10px;align-items:center;justify-content:center}'
        '.mode-pill[data-v-83685794]{padding:6px 12px;border-radius:8px;border:1px solid #555;background:#252528;color:#d4d4d8;font-size:13px;cursor:pointer;transition:all .15s}'
        '.mode-pill-active[data-v-83685794]{background:var(--theme-color)!important;border-color:var(--theme-color)!important;color:#fff!important;font-weight:700}'
        '.stick-map-hint[data-v-83685794]{margin-top:6px;font-size:13px;color:#bbb;text-align:center}'
    )
    ren_src = replace_once(ren_src, old_css, new_css, "renderer:motion-css")

    # 5. MotionSensitiveEditor drag + rounding fix
    old_drag = 'if(this.isCustom){var s=this.$refs.svg.offsetLeft,c=this.$refs.svg.offsetTop;document.onmousemove=function(e){var l=e.clientX-s,u=e.clientY-c;'
    new_drag = 'if(this.isCustom){var rect=this.$refs.svg.getBoundingClientRect(),s=rect.left,c=rect.top;document.onmousemove=function(e){var l=e.clientX-s,u=e.clientY-c;'
    ren_src = replace_once(ren_src, old_drag, new_drag, "renderer:motion-drag")

    old_conv = 'convertXPixelToVal:function(t){return t},convertYPixelToVal:function(t){return 127-t/255*127}'
    new_conv = 'convertXPixelToVal:function(t){return Math.round(t)},convertYPixelToVal:function(t){return Math.round(127-t/255*127)}'
    ren_src = replace_once(ren_src, old_conv, new_conv, "renderer:motion-round")

    # 6. Motion component methods + computed + live telemetry + Driving Mode
    old_mounted_end = 'l.a.on("RequireSync",(function(){return t.syncModel(),!0}),this)}'
    new_mounted_end = (
        'l.a.on("RequireSync",(function(){return t.syncModel(),!0}),this),'
        'this._onLsLive=function(e){t.liveStick.lx=e.x||0,t.liveStick.ly=e.y||0},'
        'this._onRsLive=function(e){t.liveStick.rx=e.x||0,t.liveStick.ry=e.y||0},'
        'u.EventBus.$on("onGamepadLSMoving",this._onLsLive),'
        'u.EventBus.$on("onGamepadRSMoving",this._onRsLive)}'
    )
    # Wait: in Motion module, EventBus is imported as `p`? Let's check variable name in Motion module!
    # In Motion module, earlier we read: `l=n(1),u=n(5),f=n(12),d=n(36),p=n(2)` — `u` is `n(5)` (requestToSave), `p` is `n(2)` (EventBus)!
    new_mounted_end = (
        'l.a.on("RequireSync",(function(){return t.syncModel(),!0}),this),'
        'this._onLsLive=function(e){t.liveStick.lx=e.x||0,t.liveStick.ly=e.y||0},'
        'this._onRsLive=function(e){t.liveStick.rx=e.x||0,t.liveStick.ry=e.y||0},'
        'p.EventBus.$on("onGamepadLSMoving",this._onLsLive),'
        'p.EventBus.$on("onGamepadRSMoving",this._onRsLive)}'
    )
    ren_src = replace_once(ren_src, old_mounted_end, new_mounted_end, "renderer:motion-mounted")

    old_destroyed = 'destroyed:function(){l.a.off("ResetPageSetting",this),l.a.off("RequireSync",this)}'
    new_destroyed = (
        'destroyed:function(){l.a.off("ResetPageSetting",this),l.a.off("RequireSync",this),'
        'this._onLsLive&&p.EventBus.$off("onGamepadLSMoving",this._onLsLive),'
        'this._onRsLive&&p.EventBus.$off("onGamepadRSMoving",this._onRsLive)}'
    )
    ren_src = replace_once(ren_src, old_destroyed, new_destroyed, "renderer:motion-destroyed")

    old_reset = 't.model.ReversVertical=!1,Object(u.requestToSave)(t.saveProfileAsync),!1})'
    new_reset = 't.model.ReversVertical=!1,t.sensitivityValue=100,Object(u.requestToSave)(t.saveProfileAsync),!1})'
    ren_src = replace_once(ren_src, old_reset, new_reset, "renderer:motion-reset")

    old_comp = 'Point2:function(){return{x:this.model.OriginalData2,y:this.model.TargetData2}},ActivateBehaviorText:'
    new_comp = (
        'Point2:function(){return{x:this.model.OriginalData2,y:this.model.TargetData2}},'
        'gyroSensitivity:function(){return window.BlitzProAddons.curveToSensitivity(this.model)},'
        'isDrivingMode:function(){return!this.model.MapSelection&&1==this.model.ActiveAxis&&1==this.model.MotionAxis&&2==this.model.ActivateBehavior},'
        'isAimMode:function(){return!!this.model.MapSelection&&0==this.model.ActiveAxis&&0==this.model.MotionAxis&&0!=this.model.ActivateBehavior},'
        'liveStickReadout:function(){var t=this.model.MapSelection?this.liveStick.rx:this.liveStick.lx,e=this.model.MapSelection?this.liveStick.ry:this.liveStick.ly;return"X: "+Math.round(100*t)+"%  Y: "+Math.round(100*e)+"%"},'
        'ActivateBehaviorText:'
    )
    ren_src = replace_once(ren_src, old_comp, new_comp, "renderer:motion-computed")

    old_data = 'data:function(){return{mappingList:[],highlightKey:"",showDialog:!1,originalKey:"",model:{'
    new_data = 'data:function(){return{sensitivityValue:100,liveStick:{lx:0,ly:0,rx:0,ry:0},mappingList:[],highlightKey:"",showDialog:!1,originalKey:"",model:{'
    ren_src = replace_once(ren_src, old_data, new_data, "renderer:motion-data")

    old_sync = 'syncModel:function(){for(var t in this.$store.getters.getCurrentProfile.MotionConfig)this.model[t]=this.$store.getters.getCurrentProfile.MotionConfig[t]},sensitivityChanged:function(t){var e=t.x1,n=t.y1,i=t.x2,r=t.y2;this.model.OriginalData1==e&&this.model.TargetData1==n&&this.model.OriginalData2==i&&this.model.TargetData2==r||(this.model.OriginalData1=e,this.model.TargetData1=n,this.model.OriginalData2=i,this.model.TargetData2=r,Object(u.requestToSave)(this.saveProfileAsync))},'
    new_sync = (
        'syncModel:function(){for(var t in this.$store.getters.getCurrentProfile.MotionConfig)this.model[t]=this.$store.getters.getCurrentProfile.MotionConfig[t];this.sensitivityValue=this.gyroSensitivity},'
        'sensitivityChanged:function(t){var e=Math.round(t.x1),n=Math.round(t.y1),i=Math.round(t.x2),r=Math.round(t.y2);this.model.OriginalData1==e&&this.model.TargetData1==n&&this.model.OriginalData2==i&&this.model.TargetData2==r||(this.model.OriginalData1=e,this.model.TargetData1=n,this.model.OriginalData2=i,this.model.TargetData2=r,this.sensitivityValue=this.gyroSensitivity,Object(u.requestToSave)(this.saveProfileAsync))},'
        'applySensitivity:function(t,e){'
        'var n=window.BlitzProAddons.sensitivityToCurve(t);'
        'this.sensitivityValue=n.percent;'
        'this.model.ResponseLevel=4,this.model.OriginalData1=n.x1,this.model.TargetData1=n.y1,this.model.OriginalData2=n.x2,this.model.TargetData2=n.y2;'
        'e&&Object(u.requestToSave)(this.saveProfileAsync)'
        '},'
        'stepSensitivity:function(t){this.applySensitivity(this.sensitivityValue+t,!0)},'
        'setDrivingMode:function(t){'
        '"driving"===t?(this.model.MapSelection=!1,this.model.ActiveAxis=1,this.model.MotionAxis=1,this.model.ActivateBehavior=2,0==this.model.AntiDeadzone&&(this.model.AntiDeadzone=5),Object(u.requestToSave)(this.saveProfileAsync)):'
        '"aim"===t&&(this.model.MapSelection=!0,this.model.ActiveAxis=0,this.model.MotionAxis=0,0==this.model.ActivateBehavior&&(this.model.ActivateBehavior=1),Object(u.requestToSave)(this.saveProfileAsync))'
        '},'
    )
    ren_src = replace_once(ren_src, old_sync, new_sync, "renderer:motion-methods")

    old_setlevel = 'setLevel:function(t){this.model.ResponseLevel=t,Object(u.requestToSave)(this.saveProfileAsync)}'
    new_setlevel = 'setLevel:function(t){var e=this;this.model.ResponseLevel=t,this.$nextTick((function(){e.sensitivityValue=e.gyroSensitivity})),Object(u.requestToSave)(this.saveProfileAsync)}'
    ren_src = replace_once(ren_src, old_setlevel, new_setlevel, "renderer:motion-setlevel")

    # 7. Motion render template (1-unit fractional sensitivity + Driving Mode buttons)
    old_tpl_left = 'n("div",{staticClass:"stretch-row side-row-head"},[n("label",[t._v(t._s(t.$t("AntiDeadzone")))])]),t._v(" "),n("div",{staticClass:"stretch-row"},[n("RangeSlideBar",{attrs:{showMin:!1,showText:!1,initialMax:t.model.AntiDeadzone},on:{Changed:t.changeAntiDeadzone}})],1)])'
    new_tpl_left = (
        'n("div",{staticClass:"stretch-row side-row-head sens-header"},[n("label",[t._v(t._s(t.$t("AntiDeadzone")))]),n("span",{staticClass:"sens-badge"},[t._v(t._s(t.model.AntiDeadzone)+"%")])]),t._v(" "),n("div",{staticClass:"stretch-row"},[n("RangeSlideBar",{attrs:{showMin:!1,showText:!1,initialMax:t.model.AntiDeadzone},on:{Changed:t.changeAntiDeadzone}})],1),t._v(" "),'
        'n("div",{staticClass:"stretch-row side-row-head sens-header"},[n("label",[t._v("Gyro Sensitivity")]),n("span",{staticClass:"sens-badge"},[t._v(t._s(t.sensitivityValue)+"% ("+t._s((t.sensitivityValue/100).toFixed(2))+"x)")])]),t._v(" "),'
        'n("div",{staticClass:"stretch-row sens-row"},['
        'n("button",{staticClass:"sens-btn",attrs:{type:"button",title:"Decrease 1%"},on:{click:function(){return t.stepSensitivity(-1)}}},[t._v("-")]),'
        'n("input",{staticClass:"sens-slider",attrs:{type:"range",min:"10",max:"400",step:"1"},domProps:{value:t.sensitivityValue},on:{input:function(e){return t.applySensitivity(e.target.value,!1)},change:function(e){return t.applySensitivity(e.target.value,!0)}}}),'
        'n("button",{staticClass:"sens-btn",attrs:{type:"button",title:"Increase 1%"},on:{click:function(){return t.stepSensitivity(1)}}},[t._v("+")]),'
        'n("input",{staticClass:"sens-num",attrs:{type:"number",min:"10",max:"400",step:"1",title:"Exact Sensitivity %"},domProps:{value:t.sensitivityValue},on:{change:function(e){return t.applySensitivity(e.target.value,!0)}}}),'
        'n("button",{staticClass:"sens-reset",attrs:{type:"button",title:"Reset 100%"},on:{click:function(){return t.applySensitivity(100,!0)}}},[t._v("100%")])'
        '])])'
    )
    ren_src = replace_once(ren_src, old_tpl_left, new_tpl_left, "renderer:motion-tpl-left")

    old_tpl_center = 'n("label",{staticClass:"btn-label"},[t._v(t._s(t.$t("Aim")))])],1)],1)'
    new_tpl_center = (
        'n("label",{staticClass:"btn-label"},[t._v(t._s(t.$t("Aim")))])],1),'
        't._v(" "),n("div",{staticClass:"mode-bar"},['
        'n("button",{class:{"mode-pill":!0,"mode-pill-active":t.isDrivingMode},attrs:{type:"button",title:"Roll tilt steers Left Stick X (Always On)"},on:{click:function(){return t.setDrivingMode("driving")}}},[t._v("Driving Mode (Wheel)")]),'
        'n("button",{class:{"mode-pill":!0,"mode-pill-active":t.isAimMode},attrs:{type:"button",title:"Yaw+Pitch aims Right Stick"},on:{click:function(){return t.setDrivingMode("aim")}}},[t._v("Aim Mode (FPS)")])'
        ']),'
        't._v(" "),n("div",{staticClass:"stick-map-hint"},[t._v(t._s(t.isDrivingMode?"Driving Mode: Roll -> Left Stick X · "+t.liveStickReadout:(t.model.MapSelection?"Gyro -> Right Stick (Aim) · ":"Gyro -> Left Stick (Steer) · ")+t.liveStickReadout))])'
        '],1)'
    )
    ren_src = replace_once(ren_src, old_tpl_center, new_tpl_center, "renderer:motion-tpl-center")

    return ren_src


def main():
    main_orig = os.path.join(DIST, "main.js.orig")
    ren_orig = os.path.join(DIST, "renderer.js.orig")
    main_out = os.path.join(DIST, "main.js")
    ren_out = os.path.join(DIST, "renderer.js")

    if not os.path.exists(main_orig):
        with open(main_out, "rb") as f:
            data = f.read()
        with open(main_orig, "wb") as f:
            f.write(data)
    if not os.path.exists(ren_orig):
        with open(ren_out, "rb") as f:
            data = f.read()
        with open(ren_orig, "wb") as f:
            f.write(data)

    with open(main_orig, "r", encoding="utf-8") as f:
        patched_main = patch_main(f.read())
    with open(main_out, "w", encoding="utf-8") as f:
        f.write(patched_main)

    with open(ren_orig, "r", encoding="utf-8") as f:
        patched_ren = patch_renderer(f.read())
    with open(ren_out, "w", encoding="utf-8") as f:
        f.write(patched_ren)

    print("Successfully patched main.js and renderer.js!")


if __name__ == "__main__":
    main()
