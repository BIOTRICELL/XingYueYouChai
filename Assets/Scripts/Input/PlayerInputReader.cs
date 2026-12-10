using System;
using UnityEngine;
using UnityEngine.InputSystem;

namespace XingYueYouChai.Input
{
    /// <summary>
    /// 统一读取玩家输入，再把按键消息传递给其他角色脚本。
    /// </summary>
    public sealed class PlayerInputReader : MonoBehaviour
    {
        [SerializeField]
        private InputActionAsset inputActions;

        private InputActionMap gameplayMap;
        private InputAction moveAction;
        private InputAction jumpAction;
        private InputAction interactAction;

        public event Action JumpPressed;
        public event Action JumpReleased;
        public event Action InteractPressed;

        public float MoveInput => moveAction == null ? 0f : moveAction.ReadValue<float>();
        public bool JumpHeld => jumpAction != null && jumpAction.IsPressed();

        private void Awake()
        {
            if (inputActions == null)
            {
                Debug.LogError("PlayerInputReader 没有指定 Input Action Asset。", this);
                enabled = false;
                return;
            }

            // 通过资源中的名称找到角色需要的三个 Action。
            gameplayMap = inputActions.FindActionMap("Gameplay", true);
            moveAction = gameplayMap.FindAction("Move", true);
            jumpAction = gameplayMap.FindAction("Jump", true);
            interactAction = gameplayMap.FindAction("Interact", true);
        }

        private void OnEnable()
        {
            if (gameplayMap == null)
            {
                return;
            }

            // started 表示按下，canceled 表示松开。
            jumpAction.started += OnJumpStarted;
            jumpAction.canceled += OnJumpCanceled;
            interactAction.started += OnInteractStarted;
            gameplayMap.Enable();
        }

        private void OnDisable()
        {
            if (gameplayMap == null)
            {
                return;
            }

            jumpAction.started -= OnJumpStarted;
            jumpAction.canceled -= OnJumpCanceled;
            interactAction.started -= OnInteractStarted;
            gameplayMap.Disable();
        }

        private void OnJumpStarted(InputAction.CallbackContext context)
        {
            JumpPressed?.Invoke();
        }

        private void OnJumpCanceled(InputAction.CallbackContext context)
        {
            JumpReleased?.Invoke();
        }

        private void OnInteractStarted(InputAction.CallbackContext context)
        {
            InteractPressed?.Invoke();
        }
    }
}
