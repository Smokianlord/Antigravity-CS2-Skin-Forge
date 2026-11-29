"""Opt-in frozen-app checks used when validating a Windows release."""
import json
import os
from pathlib import Path
import traceback


def run(args):
    if not args:
        return 2
    report_path = Path(args[0]).resolve()
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report = {"success": False}
    window = None
    try:
        os.environ["QT_QPA_PLATFORM"] = "offscreen"
        from PIL import Image, ImageDraw
        from PySide6.QtCore import QSettings, QThreadPool
        from PySide6.QtWidgets import QApplication, QAbstractSlider
        import skinforge_core as core
        import gui_app

        scratch = report_path.parent / (report_path.stem + "-files")
        scratch.mkdir(exist_ok=True)
        # Do not read or write the user's normal application settings or folders.
        QSettings.setDefaultFormat(QSettings.Format.IniFormat)
        for scope in (QSettings.Scope.UserScope, QSettings.Scope.SystemScope):
            QSettings.setPath(QSettings.Format.IniFormat, scope, str(scratch / "settings"))
        core.default_input_folder = str(scratch / "Input_Textures")
        core.default_out_folder = str(scratch / "Output_Renders")
        core.default_blend_folder = str(scratch / "Output_Project_Files")
        core.preview_cache_dir = str(scratch / "preview")
        app = QApplication.instance() or QApplication([])
        app.setStyle("Fusion")
        app.setStyleSheet(gui_app.QSS)
        window = gui_app.MainWindow()
        assert Path(window.cfg.fileName()).resolve().is_relative_to(scratch.resolve()), "Settings leaked to user profile"
        window.show()
        app.processEvents()
        assert core.APP_VERSION in window.windowTitle(), "Wrong application version"
        # Exercise the actual Qt controls, including typed entry and track clicks.
        for name in ("f_x", "f_y", "f_scale", "f_bright", "f_cont", "f_sat"):
            field = getattr(window, name)
            placement = name in ("f_x", "f_y", "f_scale")
            step = 0.0001 if placement else 0.01
            value = 0.2734 if placement else 0.27
            field.spin.lineEdit().setText(str(value))
            field.spin.interpretText()
            assert abs(field.value() - value) < 1e-9, name + " rounded typed precision"
            field.spin.stepUp()
            assert abs(field.value() - (value + step)) < 1e-9, name + " has a coarse spin step"
            field.slider.triggerAction(QAbstractSlider.SliderAction.SliderSingleStepAdd)
            assert abs(field.value() - (value + 2 * step)) < 1e-9, name + " has a coarse arrow step"
            field.slider.triggerAction(QAbstractSlider.SliderAction.SliderPageStepAdd)
            assert abs(field.value() - (value + 3 * step)) < 1e-9, name + " has a coarse track-click step"
            emitted = []
            field.changed.connect(emitted.append)
            field.setValue(value, emit=False)
            field.changed.disconnect(emitted.append)
            assert not emitted and field.slider.value() == round(value / step), name + " emitted on emit=False"
            field.setValue(field._default)
        # Confirm that all four digits survive collection and the Blender command.
        window.f_x.setValue(0.1234)
        window.f_y.setValue(-0.5678)
        window.f_scale.setValue(1.2345)
        precision_settings = window.collect_settings()
        weapons = core.scan_weapons()
        assert len(weapons) == 35, "Weapon models are missing"
        weapon = next(w for w in weapons if w["name"] == "AK-47")
        command = core.build_command(core.find_blender(), weapon, "precision-test.png",
                                     "precision-output.png", "SKIP", "Preview",
                                     precision_settings, transparent=True)
        assert command[-5:-2] == ["0.1234", "-0.5678", "1.2345"], "Placement precision lost before rendering"
        for name in ("f_x", "f_y", "f_scale"):
            field = getattr(window, name)
            field.setValue(field._default)
        assert Path(core.blender_script).is_file(), "Renderer is missing"
        assert Path(weapon["normal"]).is_file(), "AK-47 normal map is missing"
        assert Path(weapon["rough"]).is_file(), "AK-47 roughness map is missing"
        settings = window.collect_settings()
        assert settings.lighting == "Studio Pro", "Unexpected fresh-install lighting"
        report.update(version=core.APP_VERSION, weapons=len(weapons),
                      normal_maps=sum(w["normal"] != "NONE" for w in weapons),
                      roughness_maps=sum(w["rough"] != "NONE" for w in weapons),
                      renderer=core.blender_script, qt_window=True,
                      placement_step=0.0001, color_step=0.01)
        window.close()
        window = None
        QThreadPool.globalInstance().waitForDone()

        if "--render" in args:
            texture = scratch / "palette.png"
            image = Image.new("RGB", (512, 512))
            draw = ImageDraw.Draw(image)
            colors = [(128, 128, 128), (220, 220, 220), (230, 110, 20),
                      (190, 30, 130), (30, 160, 170), (30, 30, 30)]
            for i, color in enumerate(colors):
                draw.rectangle((0, i * 512 // 6, 511, (i + 1) * 512 // 6), fill=color)
            image.save(texture)
            report["renders"] = []
            for engine in core.ENGINES:
                settings.engine = engine
                settings.compute = "GPU Only"
                settings.quality = "Fast Draft"
                out = scratch / ("render-" + engine.split()[0] + ".png")
                command = core.build_command(core.find_blender(), weapon, str(texture),
                                             str(out), "SKIP", settings.quality,
                                             settings, transparent=True)
                core.run_blender(command)
                with Image.open(out) as rendered:
                    assert rendered.size == (1280, 720), "Wrong render resolution"
                    assert rendered.getchannel("A").getextrema() == (0, 255), "Invalid silhouette"
                report["renders"].append({"engine": engine, "image": str(out)})
            # Verify live preview works even when Format is set to JPEG, and exports apply solid backgrounds.
            verify_win = gui_app.MainWindow()
            try:
                verify_win.cb_engine.setCurrentText(core.ENGINES[1])
                verify_win.cb_quality.setCurrentText(core.QUALITY_PRESETS[0])
                verify_win.cb_fmt.setCurrentText("JPEG")
                verify_win.cb_bg.setCurrentText("Green Screen")
                verify_win.chk_transparent.setChecked(False)
                verify_win.chk_blend.setChecked(False)
                preview_settings = verify_win.collect_settings()
                captured = []
                verify_win.bridge.preview_done.connect(captured.append)
                verify_win._preview_worker(weapon, str(texture), preview_settings, core.find_blender())
                app.processEvents()
                assert captured and captured[0][0].getchannel("A").getextrema() == (0, 255), "Preview failed in JPEG mode"

                export_dir = scratch / "exports"
                export_dir.mkdir(exist_ok=True)
                job_done = []
                verify_win.bridge.job_done.disconnect(verify_win._on_job_done)
                verify_win.bridge.job_done.connect(lambda ok, bad, can: job_done.append((ok, bad, can)))
                verify_win._run_jobs(
                    [(weapon, str(texture))], preview_settings, (1.0, 1.0, 1.0),
                    core.BACKGROUNDS["Green Screen"], str(export_dir), str(export_dir), core.find_blender()
                )
                app.processEvents()
                assert job_done == [(1, 0, False)], f"JPEG batch export failed: {job_done}"
                jpg_out = export_dir / f"True3D_{weapon['id']}_palette_PlaySide.jpg"
                with Image.open(jpg_out) as exported:
                    r, g, b = exported.getpixel((0, 0))
                    assert r < 25 and g > 230 and b < 25, f"Background color missing in JPEG export: {(r, g, b)}"
                report["jpeg_preview_and_bg_export"] = True
            finally:
                verify_win.close()
                QThreadPool.globalInstance().waitForDone()
        report["success"] = True
    except Exception:
        report["error"] = traceback.format_exc()
    finally:
        if window is not None:
            window.close()
        report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return 0 if report["success"] else 1
