from pathlib import Path
import re, shutil, sys

project = Path(sys.argv[1])
source = project / "Assets" / "Scripts" / "Assembly-CSharp"
if not source.is_dir():
    raise SystemExit(f"Original managed scripts not found: {source}")

def replace_once(path, old, new, expected=1):
    text = path.read_text(encoding="utf-8")
    count = text.count(old)
    if count != expected:
        raise SystemExit(f"{path.name}: expected {expected} occurrence(s) of {old!r}; found {count}")
    path.write_text(text.replace(old, new), encoding="utf-8")

replace_once(source/"PlayerMovement.cs", 'float axis = Input.GetAxis("Horizontal");', 'float axis = MobileInput.Move.x;')
replace_once(source/"PlayerMovement.cs", 'float axis2 = Input.GetAxis("Vertical");', 'float axis2 = MobileInput.Move.y;')
replace_once(source/"PlayerMovement.cs", 'if (Input.GetButtonDown("Jump") && isGrounded)', 'if (MobileInput.JumpDown && isGrounded)')
replace_once(source/"MouseLook.cs", 'float num = Input.GetAxis("Mouse X") * mouseSensitivity * Time.deltaTime;', 'float num = Input.GetAxis("Mouse X") * mouseSensitivity * Time.deltaTime + MobileInput.LookDelta.x * mouseSensitivity * 0.001f;')
replace_once(source/"MouseLook.cs", 'float num2 = Input.GetAxis("Mouse Y") * mouseSensitivity * Time.deltaTime;', 'float num2 = Input.GetAxis("Mouse Y") * mouseSensitivity * Time.deltaTime + MobileInput.LookDelta.y * mouseSensitivity * 0.001f;')
replace_once(source/"ShootManager.cs", 'Input.GetMouseButtonDown(0)', 'MobileInput.FireDown')
replace_once(source/"ShootManager.cs", 'Input.GetMouseButton(0)', 'MobileInput.FireHeld')
replace_once(source/"ShootManager.cs", 'Input.GetMouseButtonUp(0)', 'MobileInput.FireUp', 2)
replace_once(source/"ShootManager.cs", 'Input.GetMouseButtonDown(1)', 'MobileInput.SuperDown', 2)
p = source/"CharacterDash.cs"
text = p.read_text(encoding="utf-8")
dash_pattern = r'Input\.GetKeyDown\(\s*(?:\(KeyCode\)\s*304|KeyCode\.LeftShift)\s*\)'
text, count = re.subn(dash_pattern, lambda m: "(" + m.group(0) + " || MobileInput.DashDown)", text, count=1)
if count != 1:
    raise SystemExit("CharacterDash Shift input could not be identified safely")
p.write_text(text, encoding="utf-8")

p = source/"GameManager.cs"
text = p.read_text(encoding="utf-8")
pattern = r'private void Update\(\)\s*\{.*?\n\t\}'
replacement = '''private void Update()
\t{
\t\tif (TutorialManager.inTutorial) return;
\t\tbool pausePressed = Input.GetKeyDown((KeyCode)27) || MobileInput.PauseDown;
\t\tif (!pausePressed || PlayerHealth.playerDead || IntroCamera.intro) return;
\t\tif (!PlayerMovement.freezePlayer)
\t\t{
\t\t\tescapePressed = true;
\t\t\tHideCursor();
\t\t\tPlayerMovement.freezePlayer = true;
\t\t\tpauseMenu.SetActive(true);
\t\t\tPauseGame();
\t\t}
\t\telse
\t\t{
\t\t\tif (optionMenu.activeInHierarchy) optionMenu.SetActive(false);
\t\t\tif (!regMenu.activeInHierarchy) regMenu.SetActive(true);
\t\t\tescapePressed = false;
\t\t\tResumeGame();
\t\t}
\t}'''
text, count = re.subn(pattern, replacement, text, count=1, flags=re.S)
if count != 1:
    raise SystemExit("GameManager.Update could not be patched safely")
p.write_text(text, encoding="utf-8")

replace_once(source/"TutorialManager.cs", 'Input.GetMouseButtonDown(0)', 'MobileInput.AnyTapDown')
p = source/"TutorialManager.cs"
text = p.read_text(encoding="utf-8")
escape_pattern = r'Input\.GetKeyDown\(\s*(?:\(KeyCode\)\s*27|KeyCode\.Escape)\s*\)'
text, count = re.subn(escape_pattern, lambda m: "(" + m.group(0) + " || MobileInput.PauseDown)", text, count=1)
if count != 1:
    raise SystemExit("TutorialManager Escape input could not be identified safely")
p.write_text(text, encoding="utf-8")
p = source/"LevelSelectManager.cs"
text = p.read_text(encoding="utf-8")
escape_pattern = r'Input\.GetKeyDown\(\s*(?:\(KeyCode\)\s*27|KeyCode\.Escape)\s*\)'
text, count = re.subn(escape_pattern, lambda m: "(" + m.group(0) + " || MobileInput.PauseDown)", text, count=1)
if count != 1:
    raise SystemExit("LevelSelectManager Escape input could not be identified safely")
p.write_text(text, encoding="utf-8")
replace_once(source/"Interactable.cs", 'if (isInRange && Input.GetKeyDown(interactKey))', 'if (isInRange && (Input.GetKeyDown(interactKey) || MobileInput.InteractDown))')
replace_once(source/"WDragRotation.cs", 'Input.GetAxisRaw("Mouse X") * multiplier', 'Input.GetAxisRaw("Mouse X") * multiplier + MobileInput.LookDelta.x * multiplier * 0.01f')
replace_once(source/"WDragRotation.cs", 'Input.GetAxisRaw("Mouse Y") * multiplier', 'Input.GetAxisRaw("Mouse Y") * multiplier + MobileInput.LookDelta.y * multiplier * 0.01f')
replace_once(source/"SG.cs", 'Input.GetButtonDown("Fire1")', '(Input.GetButtonDown("Fire1") || MobileInput.FireDown)')
replace_once(source/"SG.cs", 'Input.GetButtonDown("Fire2")', '(Input.GetButtonDown("Fire2") || MobileInput.SuperDown)')

repo_mobile = Path(__file__).with_name("MobileInput.cs")
shutil.copy2(repo_mobile, source/"MobileInput.cs")
summary = [
    "Mobile touch patch applied to the AssetRipper-exported source tree.",
    "Modified: PlayerMovement, MouseLook, ShootManager, CharacterDash, GameManager, TutorialManager, LevelSelectManager, Interactable, WDragRotation, SG.",
    "Added: MobileInput.cs (virtual movement, swipe look, jump, fire, super, dash, pause, contextual interact).",
    "Original scenes, prefabs, textures, models, audio, and animation assets were not modified.",
    "This patch is source-level only; Unity compilation and APK runtime remain separate verification gates."
]
(project/"ANDROID-TOUCH-PATCH.txt").write_text("\n".join(summary)+"\n", encoding="utf-8")
print("\n".join(summary))
