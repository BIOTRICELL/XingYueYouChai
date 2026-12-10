using System.Collections;
using UnityEngine;

namespace XingYueYouChai.Player
{
    [RequireComponent(
        typeof(Animator),
        typeof(Rigidbody2D),
        typeof(PlayerMotor))]
    public sealed class PlayerAnimation : MonoBehaviour
    {
        // Animator.StringToHash 可以避免每帧重复使用字符串查找参数。
        private static readonly int VelocityX = Animator.StringToHash("VelocityX");
        private static readonly int VelocityY = Animator.StringToHash("VelocityY");
        private static readonly int IsGrounded = Animator.StringToHash("IsGrounded");
        private static readonly int IsGliding = Animator.StringToHash("IsGliding");
        private static readonly int Deliver = Animator.StringToHash("Deliver");

        private Animator animator;
        private Rigidbody2D body;
        private PlayerMotor motor;
        private PlayerPhysicsCheck physicsCheck;
        private Coroutine deliveryRoutine;

        private void Awake()
        {
            animator = GetComponent<Animator>();
            body = GetComponent<Rigidbody2D>();
            motor = GetComponent<PlayerMotor>();
            physicsCheck = GetComponent<PlayerPhysicsCheck>();
        }

        private void Update()
        {
            // 这里只向 Animator 提供角色状态，动画切换由 Animator 连线负责。
            // 水平速度取绝对值，让左右移动共用同一套动画判断。
            animator.SetFloat(VelocityX, Mathf.Abs(body.velocity.x));
            animator.SetFloat(VelocityY, body.velocity.y);
            animator.SetBool(IsGrounded, physicsCheck.IsGrounded);
            animator.SetBool(IsGliding, motor.IsGliding);
        }

        public void PlayDelivery()
        {
            if (deliveryRoutine == null)
            {
                deliveryRoutine = StartCoroutine(PlayDeliveryRoutine());
            }
        }

        private IEnumerator PlayDeliveryRoutine()
        {
            motor.SetMovementLocked(true);
            animator.SetTrigger(Deliver);

            // 等待 Animator 进入 Deliver 状态。
            while (!animator.GetCurrentAnimatorStateInfo(0).IsName("Deliver"))
            {
                yield return null;
            }

            // Deliver 播放结束并离开该状态后，恢复玩家操作。
            while (animator.GetCurrentAnimatorStateInfo(0).IsName("Deliver"))
            {
                yield return null;
            }

            motor.SetMovementLocked(false);
            deliveryRoutine = null;
        }

        private void OnDisable()
        {
            motor?.SetMovementLocked(false);
            deliveryRoutine = null;
        }
    }
}
