/**
 * Unified Action Input (Patpat Game Studio):
 * - Maps Keyboard, Mouse, HTML5 Gamepad API, and Mobile Touch into one semantic ActionState
 * - Scaled Radial Deadzone (never axial) for smooth analog movement
 * - Dynamic activeDevice detection for live UI glyph switching (KB/Xbox/PS/SteamDeck/Touch)
 * - clearKeys() prevents stuck keys on Alt-Tab / window.blur
 */

export type InputDevice = 'kb_mouse' | 'xbox' | 'playstation' | 'steamdeck' | 'touch' | 'generic';

export interface ActionState {
  moveX: number;
  moveY: number;
  jump: boolean;
  jumpPressed: boolean;
  attack: boolean;
  attackPressed: boolean;
  restartPressed: boolean;
  activeDevice: InputDevice;
}

export interface TouchInputPatch {
  moveX?: number;
  moveY?: number;
  jump?: boolean;
  attack?: boolean;
  restart?: boolean;
}

export function scaledRadialDeadzone(x: number, y: number, deadzone = 0.15): { x: number; y: number } {
  const mag = Math.hypot(x, y);
  if (!Number.isFinite(mag) || mag < deadzone) {
    return { x: 0, y: 0 };
  }
  const scaled = Math.min((mag - deadzone) / (1 - deadzone), 1);
  return { x: (x / mag) * scaled, y: (y / mag) * scaled };
}

export function detectGamepadFamily(gamepadId: string): InputDevice {
  const id = gamepadId.toLowerCase();
  if (id.includes('steam deck') || id.includes('valve')) return 'steamdeck';
  if (id.includes('playstation') || id.includes('dualshock') || id.includes('dualsense') || id.includes('sony')) {
    return 'playstation';
  }
  if (id.includes('xbox') || id.includes('xinput') || id.includes('microsoft')) return 'xbox';
  return 'generic';
}

export class InputManager {
  private readonly keysHeld = new Set<string>();
  private readonly keysPressed = new Set<string>();
  private prevGamepadButtons: boolean[] = [];
  private touchMoveX = 0;
  private touchMoveY = 0;
  private touchJump = false;
  private prevTouchJump = false;
  private touchAttack = false;
  private prevTouchAttack = false;
  private touchRestartQueued = false;
  public activeDevice: InputDevice = 'kb_mouse';

  onKeyDown(code: string): void {
    if (!this.keysHeld.has(code)) this.keysPressed.add(code);
    this.keysHeld.add(code);
    this.activeDevice = 'kb_mouse';
  }

  onKeyUp(code: string): void {
    this.keysHeld.delete(code);
  }

  /** Clears held keys/touch states on window.blur to prevent stuck inputs after Alt-Tab. */
  clearKeys(): void {
    this.keysHeld.clear();
    this.keysPressed.clear();
    this.touchMoveX = 0;
    this.touchMoveY = 0;
    this.touchJump = false;
    this.touchAttack = false;
    this.touchRestartQueued = false;
  }

  /** Updates virtual touch controls and switches activeDevice to 'touch'. */
  setTouchState(patch: TouchInputPatch): void {
    if (patch.moveX !== undefined) this.touchMoveX = Math.max(-1, Math.min(1, patch.moveX));
    if (patch.moveY !== undefined) this.touchMoveY = Math.max(-1, Math.min(1, patch.moveY));
    if (patch.jump !== undefined) this.touchJump = patch.jump;
    if (patch.attack !== undefined) this.touchAttack = patch.attack;
    if (patch.restart) this.touchRestartQueued = true;
    this.activeDevice = 'touch';
  }

  /** Polls active inputs once per simulation tick and returns semantic ActionState. */
  poll(gamepads?: readonly (Gamepad | null)[]): ActionState {
    let moveX =
      (this.keysHeld.has('ArrowRight') || this.keysHeld.has('KeyD') ? 1 : 0) -
      (this.keysHeld.has('ArrowLeft') || this.keysHeld.has('KeyA') ? 1 : 0);
    let moveY =
      (this.keysHeld.has('ArrowDown') || this.keysHeld.has('KeyS') ? 1 : 0) -
      (this.keysHeld.has('ArrowUp') || this.keysHeld.has('KeyW') ? 1 : 0);

    let jump = this.keysHeld.has('Space') || this.keysHeld.has('ArrowUp') || this.touchJump;
    let jumpPressed =
      this.keysPressed.delete('Space') ||
      this.keysPressed.delete('ArrowUp') ||
      (this.touchJump && !this.prevTouchJump);
    let attack = this.keysHeld.has('KeyJ') || this.keysHeld.has('KeyZ') || this.touchAttack;
    let attackPressed =
      this.keysPressed.delete('KeyJ') ||
      this.keysPressed.delete('KeyZ') ||
      (this.touchAttack && !this.prevTouchAttack);
    let restartPressed = this.keysPressed.delete('KeyR') || this.touchRestartQueued;

    if (Math.abs(this.touchMoveX) > Math.abs(moveX)) moveX = this.touchMoveX;
    if (Math.abs(this.touchMoveY) > Math.abs(moveY)) moveY = this.touchMoveY;
    this.prevTouchJump = this.touchJump;
    this.prevTouchAttack = this.touchAttack;
    this.touchRestartQueued = false;

    const pads =
      gamepads ??
      (typeof navigator !== 'undefined' && typeof navigator.getGamepads === 'function'
        ? navigator.getGamepads()
        : []);

    for (const pad of pads) {
      if (!pad || !pad.connected || pad.mapping !== 'standard') continue;
      const stick = scaledRadialDeadzone(pad.axes[0] ?? 0, pad.axes[1] ?? 0, 0.15);
      const dpadX = (pad.buttons[15]?.pressed ? 1 : 0) - (pad.buttons[14]?.pressed ? 1 : 0);
      const dpadY = (pad.buttons[13]?.pressed ? 1 : 0) - (pad.buttons[12]?.pressed ? 1 : 0);

      const curButtons = pad.buttons.map((b) => Boolean(b?.pressed));
      const rising = (idx: number) => Boolean(curButtons[idx] && !this.prevGamepadButtons[idx]);

      const padActive =
        stick.x !== 0 || stick.y !== 0 || dpadX !== 0 || dpadY !== 0 || curButtons.some(Boolean);
      if (padActive) {
        this.activeDevice = detectGamepadFamily(pad.id);
      }

      if (Math.abs(stick.x) > Math.abs(moveX)) moveX = stick.x;
      if (Math.abs(dpadX) > Math.abs(moveX)) moveX = dpadX;
      if (Math.abs(stick.y) > Math.abs(moveY)) moveY = stick.y;
      if (Math.abs(dpadY) > Math.abs(moveY)) moveY = dpadY;

      if (curButtons[0]) jump = true;
      if (rising(0)) jumpPressed = true;
      if (curButtons[2]) attack = true;
      if (rising(2)) attackPressed = true;
      if (rising(8)) restartPressed = true;

      this.prevGamepadButtons = curButtons;
      break;
    }

    this.keysPressed.clear();
    return {
      moveX,
      moveY,
      jump,
      jumpPressed,
      attack,
      attackPressed,
      restartPressed,
      activeDevice: this.activeDevice,
    };
  }
}
