using System;
using UnityEngine;
using XingYueYouChai.Input;

namespace XingYueYouChai.Player
{
    [RequireComponent(
        typeof(Rigidbody2D),
        typeof(PlayerInputReader),
        typeof(PlayerPhysicsCheck))]
    public sealed class PlayerMotor : MonoBehaviour
    {
        [Header("基础移动")]
        [SerializeField]
        private float moveSpeed = 5f;

        [SerializeField]
        private float jumpVelocity = 9f;

        [SerializeField]
        private float normalGravityScale = 3f;

        [Header("滑翔")]
        [SerializeField]
        private float glideGravityScale = 0.65f;

        [SerializeField]
        private float maximumGlideFallSpeed = 2f;

        [SerializeField]
        private float maximumGlideEnergy = 100f;

        [SerializeField]
        private float glideEnergyPerSecond = 25f;

        [SerializeField]
        private float groundedRechargePerSecond = 35f;

        private Rigidbody2D body;
        private PlayerInputReader input;
        private PlayerPhysicsCheck physicsCheck;

        // 输入事件发生在 Update 阶段，先记录下来，再在 FixedUpdate 中修改物理状态。
        private bool jumpRequested;
        private bool waitingForJumpRelease;
        private bool glideRequested;
        private float currentGlideEnergy;

        // 风力在角色自身移动计算完成后应用，避免水平风力被移动代码覆盖。
        private GameObject windSource;
        private Vector2 windDirection;
        private float windTargetSpeed;
        private float windAcceleration;
        private bool useImmediateWind;
        private bool movementLocked;
        private bool groundStateInitialized;
        private bool wasGrounded;

        public event Action<float, float> GlideEnergyChanged;
        public event Action<bool> GlideStateChanged;
        public event Action Jumped;
        public event Action Landed;

        public float CurrentGlideEnergy => currentGlideEnergy;
        public float MaximumGlideEnergy => maximumGlideEnergy;
        public bool IsGliding { get; private set; }

        /// <summary>
        /// 恢复指定数量的滑翔能量，但不会超过最大值。
        /// </summary>
        public void RestoreGlideEnergy(float amount)
        {
            if (amount <= 0f)
            {
                return;
            }

            SetEnergy(currentGlideEnergy + amount);
        }

        /// <summary>
        /// 记录当前风区的方向和强度。
        /// </summary>
        public void SetWind(
            GameObject source,
            Vector2 direction,
            float targetSpeed,
            float acceleration,
            bool immediate)
        {
            windSource = source;
            windDirection = direction.normalized;
            windTargetSpeed = targetSpeed;
            windAcceleration = acceleration;
            useImmediateWind = immediate;
        }

        /// <summary>
        /// 玩家离开当前风区时停止接受风力。
        /// </summary>
        public void ClearWind(GameObject source)
        {
            if (windSource == source)
            {
                windSource = null;
            }
        }

        public void SetMovementLocked(bool locked)
        {
            movementLocked = locked;

            if (movementLocked)
            {
                body.velocity = Vector2.zero;
                jumpRequested = false;
                glideRequested = false;
                SetGliding(false);
            }
        }

        private void Awake()
        {
            body = GetComponent<Rigidbody2D>();
            input = GetComponent<PlayerInputReader>();
            physicsCheck = GetComponent<PlayerPhysicsCheck>();
            currentGlideEnergy = maximumGlideEnergy;
            body.gravityScale = normalGravityScale;
        }

        private void Start()
        {
            // UI 此时已经订阅事件，主动发送一次满能量的初始值。
            GlideEnergyChanged?.Invoke(currentGlideEnergy, maximumGlideEnergy);
        }

        private void OnEnable()
        {
            input.JumpPressed += RequestJump;
            input.JumpReleased += ReleaseJump;
        }

        private void OnDisable()
        {
            input.JumpPressed -= RequestJump;
            input.JumpReleased -= ReleaseJump;

            jumpRequested = false;
            waitingForJumpRelease = false;
            glideRequested = false;
            windSource = null;
            movementLocked = false;
            SetGliding(false);
        }

        private void FixedUpdate()
        {
            if (movementLocked)
            {
                body.velocity = Vector2.zero;
                return;
            }

            bool grounded = physicsCheck.IsGrounded;

            if (!groundStateInitialized)
            {
                wasGrounded = grounded;
                groundStateInitialized = true;
            }

            MoveHorizontally(input.MoveInput);

            if (jumpRequested)
            {
                if (grounded)
                {
                    StartJump();
                    grounded = false;
                }
                else
                {
                    TryStartGlide();
                }
            }

            jumpRequested = false;

            if (grounded)
            {
                UpdateGroundedState();
            }
            else
            {
                UpdateAirborneState();
            }

            if (grounded && !wasGrounded)
            {
                Landed?.Invoke();
            }

            wasGrounded = grounded;

            ApplyWind();
        }

        private void RequestJump()
        {
            jumpRequested = true;
        }

        private void ReleaseJump()
        {
            waitingForJumpRelease = false;
            glideRequested = false;
            SetGliding(false);
        }

        private void StartJump()
        {
            body.velocity = new Vector2(body.velocity.x, jumpVelocity);

            // 起跳使用的这次按键不能同时触发滑翔。
            // 玩家必须先松开 Space，再在空中重新按下。
            waitingForJumpRelease = input.JumpHeld;
            glideRequested = false;
            Jumped?.Invoke();
        }

        private void TryStartGlide()
        {
            bool hasEnergy = currentGlideEnergy > 0f;

            if (!waitingForJumpRelease && hasEnergy)
            {
                // 只有空中的一次全新按键，才会提出滑翔请求。
                glideRequested = true;
            }
        }

        private void UpdateGroundedState()
        {
            SetGliding(false);
            waitingForJumpRelease = false;
            glideRequested = false;

            float rechargeAmount = groundedRechargePerSecond * Time.fixedDeltaTime;
            RechargeEnergy(rechargeAmount);
        }

        private void UpdateAirborneState()
        {
            bool hasEnergy = currentGlideEnergy > 0f;
            bool canGlide = glideRequested && input.JumpHeld && hasEnergy;

            if (!canGlide)
            {
                SetGliding(false);
                return;
            }

            SetGliding(true);

            float energyCost = glideEnergyPerSecond * Time.fixedDeltaTime;
            ConsumeEnergy(energyCost);

            // 滑翔时限制最大下落速度，使角色缓慢下降。
            if (body.velocity.y < -maximumGlideFallSpeed)
            {
                body.velocity = new Vector2(body.velocity.x, -maximumGlideFallSpeed);
            }

            if (currentGlideEnergy <= 0f)
            {
                glideRequested = false;
                SetGliding(false);
            }
        }

        private void MoveHorizontally(float inputValue)
        {
            body.velocity = new Vector2(inputValue * moveSpeed, body.velocity.y);

            if (Mathf.Abs(inputValue) <= 0.01f)
            {
                return;
            }

            Vector3 scale = transform.localScale;
            scale.x = Mathf.Abs(scale.x) * (inputValue < 0f ? -1f : 1f);
            transform.localScale = scale;
        }

        private void ApplyWind()
        {
            if (windSource == null || !windSource.activeInHierarchy)
            {
                windSource = null;
                return;
            }

            float currentWindSpeed = Vector2.Dot(body.velocity, windDirection);
            float newWindSpeed;

            if (useImmediateWind)
            {
                newWindSpeed = Mathf.Max(currentWindSpeed, windTargetSpeed);
            }
            else
            {
                newWindSpeed = Mathf.MoveTowards(
                    currentWindSpeed,
                    windTargetSpeed,
                    windAcceleration * Time.fixedDeltaTime);
            }

            // 只改变沿风向的速度，保留与风向垂直的原有速度。
            float speedChange = newWindSpeed - currentWindSpeed;
            body.velocity += windDirection * speedChange;
        }

        private void SetGliding(bool value)
        {
            body.gravityScale = value ? glideGravityScale : normalGravityScale;

            if (IsGliding == value)
            {
                return;
            }

            IsGliding = value;
            GlideStateChanged?.Invoke(IsGliding);
        }

        private void ConsumeEnergy(float amount)
        {
            SetEnergy(currentGlideEnergy - amount);
        }

        private void RechargeEnergy(float amount)
        {
            SetEnergy(currentGlideEnergy + amount);
        }

        private void SetEnergy(float value)
        {
            float clamped = Mathf.Clamp(value, 0f, maximumGlideEnergy);
            if (Mathf.Approximately(clamped, currentGlideEnergy))
            {
                return;
            }

            currentGlideEnergy = clamped;
            GlideEnergyChanged?.Invoke(currentGlideEnergy, maximumGlideEnergy);
        }
    }
}
