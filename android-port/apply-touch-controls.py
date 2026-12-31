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
# AssetRipper and ILSpy may spell the same Shift key differently.
p = source/"CharacterDash.cs"
text = p.read_text(encoding="utf-8")
dash_pattern = r'Input\.GetKeyDown\(\s*(?:\(KeyCode\)\s*304|KeyCode\.LeftShift)\s*\)'
text, count = re.subn(dash_pattern, lambda m: "(" + m.group(0) + " || MobileInput.DashDown)", text, count=1)
if count != 1:
    raise SystemExit("CharacterDash Shift input could not be identified safely")
p.write_text(text, encoding="utf-8")

# Replace the complete method so one pause press cannot pause and resume in the same frame.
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
replace_once(source/"GameManager.cs", 'pauseMenu.SetActive(false);', 'pauseMenu.SetActive(false);\\n\\t\\tescapePressed = false;')
replace_once(source/"TutorialManager.cs", 'Input.GetMouseButtonDown(0)', 'MobileInput.AnyTapDown')

# Touch movement also drives the original walk animation and footstep loop.
p = source/"PlayerMovement.cs"
text = p.read_text(encoding="utf-8")
pattern = r'private void PlayerMovementAnim\(\)\s*\{.*?\n\t\}'
replacement = '''private void PlayerMovementAnim()
\t{
\t\tbool moving = MobileInput.Move.sqrMagnitude > 0.01f || Input.GetKey((KeyCode)119) || Input.GetKey((KeyCode)97) || Input.GetKey((KeyCode)115) || Input.GetKey((KeyCode)100);
\t\tif (moving)
\t\t{
\t\t\tplayerAnim.SetFloat("Speed", 1f);
\t\t\tif (!sfxPlayer.isPlaying) sfxPlayer.Play();
\t\t}
\t\telse
\t\t{
\t\t\tplayerAnim.SetFloat("Speed", 0f);
\t\t\tsfxPlayer.Stop();
\t\t}
\t}'''
text, count = re.subn(pattern, replacement, text, count=1, flags=re.S)
if count != 1:
    raise SystemExit("PlayerMovementAnim could not be patched safely")
p.write_text(text, encoding="utf-8")

# Keep the original assets and scene references; only add one input adapter and patch gameplay input.
repo_mobile = Path(__file__).with_name("MobileInput.cs")
shutil.copy2(repo_mobile, source/"MobileInput.cs")
summary = [
    "Mobile touch patch applied to the AssetRipper-exported source tree.",
    "Modified: PlayerMovement, MouseLook, ShootManager, CharacterDash, GameManager, TutorialManager.",
    "Added: MobileInput.cs (virtual movement, swipe look, jump, fire, super, dash, pause).",
    "Original scenes, prefabs, textures, models, audio, and animation assets were not modified.",
    "This patch is source-level only; Unity compilation and APK runtime remain separate verification gates."
]
(project/"ANDROID-TOUCH-PATCH.txt").write_text("\n".join(summary)+"\n", encoding="utf-8")
print("\n".join(summary))
