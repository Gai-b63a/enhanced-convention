# 回転資料の操作

Python 3.10以上、PATH上のFFmpegとffprobe、比較にはPillow、描画にはBlenderを使う。リポジトリ直下での例。出力先は別の原稿や試作と混ぜない。例は正面開始・等速一周180コマの動画と、Subject コレクションを持つ作業用モデルを想定する。入力パス、解像度、注視点、スケール、コマ番号は手元の資料に合わせる。

```powershell
$s = '.agents/skills/model-from-image/scripts'
$m = 'input/reference.mp4'
$c = 'work/Match01'
python "$s/views.py" $m "$c/cache" --angles 0 37 90 180
python "$s/views.py" $m "$c/cache" --frames 18 19 20
blender -b --factory-startup --disable-autoexec input/model.blend --python-exit-code 1 -P "$s/orbit.py" -- Subject "$c/test" --target -0.465 0 0.89 --scale 2.08 --angles 38 90 180
python "$s/compare.py" "$c/result.png" "$c/cache/f000019.png" "$c/test/view-38.png" "$c/cache/f000045.png" "$c/test/view-90.png" "$c/cache/f000090.png" "$c/test/view-180.png"
```

- [views.py](views.py) は初回だけ時刻一覧を取得し、以後は元動画の絶対パス・サイズ・更新時刻が同じなら一覧とPNGを再利用する。未取得のコマは時刻でシークする。番号は0始まり。別の動画や更新後は別キャッシュを使う。途中で破損した場合も新しい場所でやり直す。
- 通常は先頭が正面で一周。逆回転は `--reverse`。例えば `--marks 0:10,90:55,180:110,270:150,360:200` は10〜199番を使い、区間内で角度をコマ数に比例させる。方向にかかわらず基準は回転開始からの進みで記す。端の360度は先頭へ戻る。角度が未知なら `--frames` の番号だけを信頼する。
- [orbit.py](orbit.py) は最上位のコレクション名と出力先を受け、現在の姿勢を固定して正投影で撮る。正面は−Yから、90度は＋Xから。注視点はワールド座標、スケールは画面長辺の幅、既定は540×720、仰角0度。`--size 幅 高さ` と `--elevation 度` で変更。透視映像は別途一致させたカメラでレンダーする。既存ファイルへの上書きはしない。
- [compare.py](compare.py) は同サイズの原画・描画の組を並べ、重ね合わせとRGB絶対差を追加する。差分は色と光にも反応する。

## 原動画の再生成

Blender 5.2.0、FFmpeg 2024-12-04、Python 3.12.14とPillow 13.0で検証。バージョンやGPUで色・圧縮差が出るため、コマ数、主要コマの輪郭と向きを比較する。配布原本を維持し、新しい場所に書き出す。

```powershell
blender -b --factory-startup --disable-autoexec input/model.blend --python-exit-code 1 -P "$s/orbit.py" -- Subject "$c/frames" --target -0.465 0 0.89 --scale 2.08 --count 180
ffmpeg -n -framerate 30 -i "$c/frames/%05d.png" -c:v libx264 -crf 14 -pix_fmt yuv420p -g 15 -movflags +faststart "$c/Subject.mp4"
ffmpeg -n -i "$c/Subject.mp4" -vf "select='eq(n,0)+eq(n,19)+eq(n,45)+eq(n,90)',scale=270:360,tile=4x1" -frames:v 1 "$c/SubjectViews.png"
```

## 変更履歴

- 2026-12-21　model-from-image を単独で導入できる構成に整理。

- 2026-12-21　回転資料の生成、指定コマの再取得、重ね合わせを追加。
