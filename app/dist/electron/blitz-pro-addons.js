/**
 * Cosmic Byte Blitz Pro - Advanced Hardware & Driving Suite Addons
 *
 * Modular UI and firmware helper layer loaded alongside the Electron renderer.
 * Exposes:
 *  - window.BlitzProAddons.sensitivityToCurve(percent)
 *  - window.BlitzProAddons.curveToSensitivity(motionConfig)
 *  - window.BlitzProAddons.createAdvancedComponent()
 */
(function () {
  "use strict";

  var electron = null;
  try {
    electron = require("electron");
  } catch (e) {
    electron = null;
  }
  var ipcRenderer = electron ? electron.ipcRenderer : null;

  var TURBO_BUTTONS = [
    { key: "CRO", label: "A" },
    { key: "CIR", label: "B" },
    { key: "SQU", label: "X" },
    { key: "TRI", label: "Y" },
    { key: "L1", label: "LB" },
    { key: "R1", label: "RB" },
    { key: "L2", label: "LT" },
    { key: "R2", label: "RT" },
    { key: "FL1", label: "L4" },
    { key: "FR1", label: "R4" },
    { key: "Up", label: "D-Up" },
    { key: "Under", label: "D-Dn" },
    { key: "Left", label: "D-Lt" },
    { key: "Right", label: "D-Rt" }
  ];

  function injectStyles() {
    if (document.getElementById("blitz-pro-addons-style")) return;
    var style = document.createElement("style");
    style.id = "blitz-pro-addons-style";
    style.textContent = [
      ".bp-page{height:100%;width:100%;display:flex;align-items:center;justify-content:center;padding:10px 28px;box-sizing:border-box;z-index:2}",
      ".bp-grid{display:grid;grid-template-columns:1fr 1fr;grid-template-rows:auto auto;gap:16px;width:100%;max-width:1180px}",
      ".bp-card{background:rgba(28,28,30,0.92);border:1px solid #3c3c40;border-radius:12px;padding:14px 18px;display:flex;flex-direction:column;gap:10px;box-sizing:border-box}",
      ".bp-card-title{font-size:16px;font-weight:700;color:#f2f2f2;display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid #333;padding-bottom:6px}",
      ".bp-sub{font-size:12px;color:#9a9aa0;font-weight:400}",
      ".bp-row{display:flex;align-items:center;justify-content:space-between;gap:10px;font-size:14px;color:#ddd}",
      ".bp-btn-group{display:flex;gap:6px;flex-wrap:wrap;align-items:center}",
      ".bp-btn{padding:6px 12px;border-radius:6px;border:1px solid #4a4a50;background:#262629;color:#e4e4e7;font-size:13px;cursor:pointer;transition:all .15s}",
      ".bp-btn:hover{border-color:var(--theme-color);color:#fff}",
      ".bp-btn.active{background:var(--theme-color);border-color:var(--theme-color);color:#fff;font-weight:600}",
      ".bp-turbo-grid{display:grid;grid-template-columns:repeat(7,1fr);gap:6px}",
      ".bp-turbo-btn{padding:6px 4px;border-radius:6px;border:1px solid #45454a;background:#232326;color:#ccc;font-size:12px;text-align:center;cursor:pointer;user-select:none}",
      ".bp-turbo-btn.active{background:var(--theme-color);border-color:var(--theme-color);color:#fff;font-weight:700}",
      ".bp-slider{-webkit-appearance:none;flex:1;height:6px;border-radius:3px;background:#444;outline:none;cursor:pointer}",
      ".bp-slider::-webkit-slider-thumb{-webkit-appearance:none;width:15px;height:15px;border-radius:50%;background:var(--theme-color);border:2px solid #fff;cursor:pointer}",
      ".bp-badge{color:var(--theme-color);font-weight:700;font-size:13px}",
      ".bp-telemetry{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}",
      ".bp-stat{background:#202023;border:1px solid #333;border-radius:8px;padding:7px 10px;display:flex;flex-direction:column;gap:2px}",
      ".bp-stat-lbl{font-size:11px;color:#8c8c94}",
      ".bp-stat-val{font-size:13px;color:#f2f2f2;font-weight:600;font-variant-numeric:tabular-nums}"
    ].join("");
    document.head.appendChild(style);
  }

  function sensitivityToCurve(percent) {
    var n = Math.max(10, Math.min(400, Math.round(Number(percent) || 100)));
    var s = n / 100;
    var x1, y1, x2, y2;
    if (n === 100) {
      x1 = 47; y1 = 24; x2 = 255; y2 = 127;
    } else if (s < 1) {
      x2 = 255;
      y2 = Math.max(2, Math.min(127, Math.round(127 * s)));
      x1 = 128;
      y1 = Math.max(1, Math.min(y2 - 1, Math.round(y2 * (x1 / 255))));
    } else {
      x2 = Math.max(2, Math.min(255, Math.round(255 / s)));
      y2 = 127;
      x1 = Math.max(1, Math.min(x2 - 1, Math.round(x2 / 2)));
      y1 = Math.max(1, Math.min(y2 - 1, Math.round(y2 * (x1 / x2))));
    }
    return { x1: x1, y1: y1, x2: x2, y2: y2, percent: n };
  }

  function curveToSensitivity(m) {
    if (!m) return 100;
    if (1 == m.ResponseLevel) {
      return Math.max(10, Math.min(400, Math.round((102 / 127) * (255 / 104) * 100)));
    }
    if (2 == m.ResponseLevel) return 100;
    if (3 == m.ResponseLevel) return 62;
    var x2 = Math.max(1, m.OriginalData2 || 255);
    var y2 = m.TargetData2 || 127;
    return Math.max(10, Math.min(400, Math.round((y2 / 127) * (255 / x2) * 100)));
  }

  function createAdvancedComponent() {
    injectStyles();
    return {
      name: "BlitzProAdvanced",
      data: function () {
        return {
          reportRate: 0,
          abxySwitch: false,
          raiseWakeUp: false,
          standbyTime: 10,
          turboSpeed: 111,
          turboStates: {},
          lsX: 0,
          lsY: 0,
          rsX: 0,
          rsY: 0,
          ltVal: 0,
          rtVal: 0,
          lastKey: "-",
          saveTimer: null
        };
      },
      created: function () {
        this.syncFromStore();
      },
      mounted: function () {
        var self = this;
        var bus = window.__blitzEventBus;
        if (bus) {
          this._onLs = function (e) { self.lsX = e.x || 0; self.lsY = e.y || 0; };
          this._onRs = function (e) { self.rsX = e.x || 0; self.rsY = e.y || 0; };
          this._onTrig = function (e) {
            self.ltVal = Math.round((e.LeftTrigger || 0) * 100);
            self.rtVal = Math.round((e.RightTrigger || 0) * 100);
          };
          this._onKey = function (e) {
            if (e && e.key) self.lastKey = e.key;
          };
          this._onSync = function () { self.syncFromStore(); };
          bus.$on("onGamepadLSMoving", this._onLs);
          bus.$on("onGamepadRSMoving", this._onRs);
          bus.$on("onTriggerChange", this._onTrig);
          bus.$on("onGamepadKeyPressDown", this._onKey);
          bus.$on("ProfileRefresh", this._onSync);
        }
      },
      destroyed: function () {
        var bus = window.__blitzEventBus;
        if (bus) {
          if (this._onLs) bus.$off("onGamepadLSMoving", this._onLs);
          if (this._onRs) bus.$off("onGamepadRSMoving", this._onRs);
          if (this._onTrig) bus.$off("onTriggerChange", this._onTrig);
          if (this._onKey) bus.$off("onGamepadKeyPressDown", this._onKey);
          if (this._onSync) bus.$off("ProfileRefresh", this._onSync);
        }
      },
      computed: {
        device: function () {
          return this.$store.getters.getCurrentDevice;
        },
        profile: function () {
          return this.$store.getters.getCurrentProfile;
        },
        turboButtons: function () {
          return TURBO_BUTTONS;
        },
        turboCpsLabel: function () {
          var s = this.turboSpeed;
          return s >= 180 ? "Ultra" : s >= 110 ? "Fast" : s >= 50 ? "Medium" : "Slow";
        }
      },
      methods: {
        syncFromStore: function () {
          var p = this.$store.getters.getCurrentProfile;
          if (!p) return;
          this.reportRate = p.ReportRate || 0;
          this.abxySwitch = !!p.ABXY_Switch_Enalbe;
          this.raiseWakeUp = !!p.RaiseWakeUp;
          this.standbyTime = null != p.StandbyTime ? p.StandbyTime : 10;
          var states = {};
          var detectedSpeed = null;
          for (var i = 0; i < TURBO_BUTTONS.length; i++) {
            var k = TURBO_BUTTONS[i].key;
            var kp = (k === "L2" || k === "R2") ? p[k] : (p.KeyProfiles && p.KeyProfiles[k]);
            states[k] = !!(kp && kp.key_basic_flag && kp.key_basic_flag.key_turbo_en);
            if (kp && kp.turbo_speed && detectedSpeed === null && states[k]) {
              detectedSpeed = kp.turbo_speed;
            }
          }
          this.turboStates = states;
          if (detectedSpeed !== null) this.turboSpeed = detectedSpeed;
        },
        emitSave: function () {
          var bus = window.__blitzEventBus;
          clearTimeout(this.saveTimer);
          this.saveTimer = setTimeout(function () {
            if (bus) bus.$emit("SaveProfile");
          }, 80);
        },
        notify: function (msg) {
          var bus = window.__blitzEventBus;
          if (bus) bus.$emit("ShowMsg", msg);
        },
        saveExtend: function () {
          var self = this;
          this.$store.dispatchPromise("setExtendData", {
            ReportRate: self.reportRate,
            ABXY_Switch_Enalbe: self.abxySwitch,
            RaiseWakeUp: self.raiseWakeUp,
            StandbyTime: Number(self.standbyTime)
          }).then(function () {
            self.emitSave();
          });
        },
        setReportRate: function (val) {
          this.reportRate = val;
          this.saveExtend();
        },
        toggleAbxy: function () {
          this.abxySwitch = !this.abxySwitch;
          this.saveExtend();
        },
        toggleRaiseWake: function () {
          this.raiseWakeUp = !this.raiseWakeUp;
          this.saveExtend();
        },
        setStandby: function (val, saveNow) {
          this.standbyTime = Math.max(0, Math.min(10, parseInt(val, 10) || 0));
          if (saveNow) this.saveExtend();
        },
        toggleTurbo: function (key) {
          var self = this;
          var next = !this.turboStates[key];
          this.$set(this.turboStates, key, next);
          this.$store.dispatchPromise("setKeyTurbo", {
            key: key,
            enabled: next,
            speed: Number(this.turboSpeed)
          }).then(function () {
            self.emitSave();
          });
        },
        applyTurboSpeed: function (val, saveNow) {
          var self = this;
          var spd = Math.max(10, Math.min(255, parseInt(val, 10) || 111));
          this.turboSpeed = spd;
          if (!saveNow) return;
          var promises = [];
          for (var i = 0; i < TURBO_BUTTONS.length; i++) {
            var k = TURBO_BUTTONS[i].key;
            promises.push(this.$store.dispatchPromise("setKeyTurbo", {
              key: k,
              enabled: !!this.turboStates[k],
              speed: spd
            }));
          }
          Promise.all(promises).then(function () {
            self.emitSave();
          });
        },
        applyProPreset: function (presetName) {
          var self = this;
          var p = JSON.parse(JSON.stringify(this.$store.getters.getCurrentProfile || {}));
          if (!p.MotionConfig || !p.TriggerConfig || !p.StickConfig) return;
          p.ReportRate = 2; // 1000Hz
          if (presetName === "driving") {
            var drvCurve = sensitivityToCurve(100);
            p.TriggerConfig.LeftTriggerCenterDeadzone = 0;
            p.TriggerConfig.LeftTriggerEdgeDeadzone = 100;
            p.TriggerConfig.RightTriggerCenterDeadzone = 0;
            p.TriggerConfig.RightTriggerEdgeDeadzone = 100;
            p.TriggerConfig.EnableQuickTrigger_Left = false;
            p.TriggerConfig.EnableQuickTrigger_Right = false;
            p.MotionConfig.MapSelection = false;
            p.MotionConfig.ActiveAxis = 1;
            p.MotionConfig.MotionAxis = 1;
            p.MotionConfig.ActivateBehavior = 2;
            p.MotionConfig.AntiDeadzone = 5;
            p.MotionConfig.ResponseLevel = 4;
            p.MotionConfig.OriginalData1 = drvCurve.x1;
            p.MotionConfig.TargetData1 = drvCurve.y1;
            p.MotionConfig.OriginalData2 = drvCurve.x2;
            p.MotionConfig.TargetData2 = drvCurve.y2;
          } else if (presetName === "fps") {
            var fpsCurve = sensitivityToCurve(140);
            p.StickConfig.LeftStickCenterDeadzone = 2;
            p.StickConfig.RightStickCenterDeadzone = 2;
            p.TriggerConfig.EnableQuickTrigger_Left = true;
            p.TriggerConfig.EnableQuickTrigger_Right = true;
            p.MotionConfig.MapSelection = true;
            p.MotionConfig.ActiveAxis = 0;
            p.MotionConfig.MotionAxis = 0;
            p.MotionConfig.ActivateBehavior = 1;
            p.MotionConfig.ActivateButton = "L2";
            p.MotionConfig.AntiDeadzone = 3;
            p.MotionConfig.ResponseLevel = 4;
            p.MotionConfig.OriginalData1 = fpsCurve.x1;
            p.MotionConfig.TargetData1 = fpsCurve.y1;
            p.MotionConfig.OriginalData2 = fpsCurve.x2;
            p.MotionConfig.TargetData2 = fpsCurve.y2;
          } else if (presetName === "fighting") {
            p.StickConfig.DPadDiagonalLock = true;
            p.TriggerConfig.EnableQuickTrigger_Left = true;
            p.TriggerConfig.EnableQuickTrigger_Right = true;
            p.MotionConfig.ActivateBehavior = 0;
          }
          this.$store.dispatchPromise("applyFullProfile", { profile: p }).then(function () {
            self.syncFromStore();
            self.emitSave();
            self.notify("Applied preset: " + presetName.toUpperCase());
          });
        },
        exportProfileJson: function () {
          var p = this.$store.getters.getCurrentProfile;
          if (!p) return;
          var payload = {
            format: "cosmic-byte-blitz-pro-profile",
            version: 1,
            exportedAt: new Date().toISOString(),
            profile: p
          };
          var blob = new Blob([JSON.stringify(payload, null, 2)], { type: "application/json" });
          var url = URL.createObjectURL(blob);
          var a = document.createElement("a");
          a.href = url;
          a.download = (p.ProfileName || "blitz-pro-profile") + ".json";
          document.body.appendChild(a);
          a.click();
          document.body.removeChild(a);
          URL.revokeObjectURL(url);
          this.notify("Profile exported to JSON");
        },
        triggerImport: function () {
          if (this.$refs.importInput) {
            this.$refs.importInput.value = "";
            this.$refs.importInput.click();
          }
        },
        onImportFile: function (e) {
          var self = this;
          var file = e.target.files && e.target.files[0];
          if (!file) return;
          var reader = new FileReader();
          reader.onload = function (ev) {
            try {
              var parsed = JSON.parse(ev.target.result);
              var prof = parsed && parsed.profile ? parsed.profile : parsed;
              if (!prof || !prof.MotionConfig || !prof.StickConfig || !prof.TriggerConfig) {
                self.notify("Invalid profile JSON file");
                return;
              }
              self.$store.dispatchPromise("applyFullProfile", { profile: prof }).then(function () {
                self.syncFromStore();
                self.emitSave();
                self.notify("Profile imported & flashed to controller");
              });
            } catch (err) {
              self.notify("Failed to parse JSON profile");
            }
          };
          reader.readAsText(file);
        },
        testVibration: function (left, right, duration) {
          var dev = this.$store.getters.getCurrentDevice;
          if (!ipcRenderer || !dev) return;
          ipcRenderer.send("vibration", {
            deviceId: dev.deviceId,
            left: left,
            right: right,
            duration: duration || 500
          });
        }
      },
      render: function (h) {
        var self = this;
        var fwStr = this.device && this.device.dfuPackageInfo
          ? (this.device.dfuPackageInfo.ControllerFirmware ? this.device.dfuPackageInfo.ControllerFirmware.Version : "2.x")
          : "N/A";
        return h("transition", { attrs: { name: "slide" } }, [
          h("div", { staticClass: "bp-page" }, [
            h("div", { staticClass: "bp-grid" }, [
              // Card 1: Hardware & System
              h("div", { staticClass: "bp-card" }, [
                h("div", { staticClass: "bp-card-title" }, [
                  h("span", ["Hardware & Polling"]),
                  h("span", { staticClass: "bp-sub" }, ["Firmware Controls"])
                ]),
                h("div", { staticClass: "bp-row" }, [
                  h("span", ["Polling Rate"]),
                  h("div", { staticClass: "bp-btn-group" }, [
                    [{ v: 0, t: "250Hz" }, { v: 1, t: "500Hz" }, { v: 2, t: "1000Hz" }].map(function (opt) {
                      return h("button", {
                        key: opt.v,
                        class: { "bp-btn": true, active: self.reportRate === opt.v },
                        attrs: { type: "button" },
                        on: { click: function () { self.setReportRate(opt.v); } }
                      }, [opt.t]);
                    })
                  ])
                ]),
                h("div", { staticClass: "bp-row" }, [
                  h("span", ["Switch ABXY Layout (A↔B, X↔Y)"]),
                  h("button", {
                    class: { "bp-btn": true, active: self.abxySwitch },
                    attrs: { type: "button" },
                    on: { click: self.toggleAbxy }
                  }, [self.abxySwitch ? "Switch Layout ON" : "Xbox Layout"])
                ]),
                h("div", { staticClass: "bp-row" }, [
                  h("span", ["Raise-to-Wake"]),
                  h("button", {
                    class: { "bp-btn": true, active: self.raiseWakeUp },
                    attrs: { type: "button" },
                    on: { click: self.toggleRaiseWake }
                  }, [self.raiseWakeUp ? "Enabled" : "Disabled"])
                ]),
                h("div", { staticClass: "bp-row" }, [
                  h("span", ["Standby Auto-Sleep"]),
                  h("input", {
                    staticClass: "bp-slider",
                    attrs: { type: "range", min: "0", max: "10", step: "1" },
                    domProps: { value: self.standbyTime },
                    on: {
                      input: function (e) { self.setStandby(e.target.value, false); },
                      change: function (e) { self.setStandby(e.target.value, true); }
                    }
                  }),
                  h("span", { staticClass: "bp-badge" }, [self.standbyTime === 0 ? "Off" : self.standbyTime + " min"])
                ])
              ]),

              // Card 2: Hardware Turbo Matrix
              h("div", { staticClass: "bp-card" }, [
                h("div", { staticClass: "bp-card-title" }, [
                  h("span", ["Hardware Turbo / Rapid-Fire"]),
                  h("span", { staticClass: "bp-badge" }, [self.turboCpsLabel + " (" + self.turboSpeed + ")"])
                ]),
                h("div", { staticClass: "bp-turbo-grid" }, self.turboButtons.map(function (b) {
                  return h("button", {
                    key: b.key,
                    class: { "bp-turbo-btn": true, active: !!self.turboStates[b.key] },
                    attrs: { type: "button", title: "Toggle Turbo on " + b.label },
                    on: { click: function () { self.toggleTurbo(b.key); } }
                  }, [b.label]);
                })),
                h("div", { staticClass: "bp-row" }, [
                  h("span", ["Turbo Rate"]),
                  h("input", {
                    staticClass: "bp-slider",
                    attrs: { type: "range", min: "10", max: "255", step: "1" },
                    domProps: { value: self.turboSpeed },
                    on: {
                      input: function (e) { self.applyTurboSpeed(e.target.value, false); },
                      change: function (e) { self.applyTurboSpeed(e.target.value, true); }
                    }
                  })
                ])
              ]),

              // Card 3: Pro Presets & Profile Backup
              h("div", { staticClass: "bp-card" }, [
                h("div", { staticClass: "bp-card-title" }, [
                  h("span", ["Pro Presets & Backup"]),
                  h("span", { staticClass: "bp-sub" }, ["1-Click Setup & JSON"])
                ]),
                h("div", { staticClass: "bp-row" }, [
                  h("span", ["Quick Presets"]),
                  h("div", { staticClass: "bp-btn-group" }, [
                    h("button", { staticClass: "bp-btn", attrs: { type: "button" }, on: { click: function () { self.applyProPreset("driving"); } } }, ["Driving Wheel"]),
                    h("button", { staticClass: "bp-btn", attrs: { type: "button" }, on: { click: function () { self.applyProPreset("fps"); } } }, ["FPS Gyro Aim"]),
                    h("button", { staticClass: "bp-btn", attrs: { type: "button" }, on: { click: function () { self.applyProPreset("fighting"); } } }, ["Fighting / D-Pad"])
                  ])
                ]),
                h("div", { staticClass: "bp-row" }, [
                  h("span", ["Profile Backup"]),
                  h("div", { staticClass: "bp-btn-group" }, [
                    h("button", { staticClass: "bp-btn", attrs: { type: "button" }, on: { click: self.exportProfileJson } }, ["Export JSON"]),
                    h("button", { staticClass: "bp-btn", attrs: { type: "button" }, on: { click: self.triggerImport } }, ["Import JSON"]),
                    h("input", {
                      ref: "importInput",
                      staticStyle: { display: "none" },
                      attrs: { type: "file", accept: ".json" },
                      on: { change: self.onImportFile }
                    })
                  ])
                ])
              ]),

              // Card 4: Live Telemetry & Vibration Test
              h("div", { staticClass: "bp-card" }, [
                h("div", { staticClass: "bp-card-title" }, [
                  h("span", ["Live Telemetry & Motors"]),
                  h("span", { staticClass: "bp-sub" }, ["FW: " + fwStr])
                ]),
                h("div", { staticClass: "bp-telemetry" }, [
                  h("div", { staticClass: "bp-stat" }, [
                    h("span", { staticClass: "bp-stat-lbl" }, ["Left Stick (X, Y)"]),
                    h("span", { staticClass: "bp-stat-val" }, [self.lsX.toFixed(2) + ", " + self.lsY.toFixed(2)])
                  ]),
                  h("div", { staticClass: "bp-stat" }, [
                    h("span", { staticClass: "bp-stat-lbl" }, ["Right Stick (X, Y)"]),
                    h("span", { staticClass: "bp-stat-val" }, [self.rsX.toFixed(2) + ", " + self.rsY.toFixed(2)])
                  ]),
                  h("div", { staticClass: "bp-stat" }, [
                    h("span", { staticClass: "bp-stat-lbl" }, ["Triggers / Last Key"]),
                    h("span", { staticClass: "bp-stat-val" }, [self.ltVal + "% / " + self.rtVal + "% · " + self.lastKey])
                  ])
                ]),
                h("div", { staticClass: "bp-row" }, [
                  h("span", ["Vibration Test"]),
                  h("div", { staticClass: "bp-btn-group" }, [
                    h("button", { staticClass: "bp-btn", attrs: { type: "button" }, on: { click: function () { self.testVibration(255, 0, 500); } } }, ["Left"]),
                    h("button", { staticClass: "bp-btn", attrs: { type: "button" }, on: { click: function () { self.testVibration(0, 255, 500); } } }, ["Right"]),
                    h("button", { staticClass: "bp-btn", attrs: { type: "button" }, on: { click: function () { self.testVibration(255, 255, 700); } } }, ["Both"]),
                    h("button", { staticClass: "bp-btn", attrs: { type: "button" }, on: { click: function () { self.testVibration(0, 0, 50); } } }, ["Stop"])
                  ])
                ])
              ])
            ])
          ])
        ]);
      }
    };
  }

  window.BlitzProAddons = {
    sensitivityToCurve: sensitivityToCurve,
    curveToSensitivity: curveToSensitivity,
    createAdvancedComponent: createAdvancedComponent
  };
})();
