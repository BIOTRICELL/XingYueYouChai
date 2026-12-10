using System;
using System.Collections;
using UnityEngine;

namespace XingYueYouChai.Interaction
{
    public sealed class VentTrap : MonoBehaviour
    {
        private static readonly int IsActiveParameter = Animator.StringToHash("IsActive");

        [Header("喷气口设置")]
        [SerializeField] private float inactiveDuration = 3f;
        [SerializeField] private float activeDuration = 1.2f;
        [SerializeField] private Collider2D damageArea;

        private Animator animator;

        public event Action<VentTrap, bool> ActiveChanged;

        private void Awake()
        {
            animator = GetComponent<Animator>();

            // 游戏开始时关闭喷气伤害判定。
            damageArea.enabled = false;
            animator.SetBool(IsActiveParameter, false);
        }

        private IEnumerator Start()
        {
            while (true)
            {
                // 保持关闭状态一段时间。
                yield return new WaitForSeconds(inactiveDuration);

                // 播放喷气启动动画，动画结束后进入 Active 状态。
                animator.SetBool(IsActiveParameter, true);
                yield return new WaitUntil(IsActiveAnimationPlaying);

                // 持续喷气期间开启伤害判定。
                damageArea.enabled = true;
                ActiveChanged?.Invoke(this, true);
                yield return new WaitForSeconds(activeDuration);

                // 关闭伤害判定，再播放喷气收束动画。
                damageArea.enabled = false;
                ActiveChanged?.Invoke(this, false);
                animator.SetBool(IsActiveParameter, false);
                yield return new WaitUntil(IsDefaultAnimationPlaying);
            }
        }

        private void OnDisable()
        {
            ActiveChanged?.Invoke(this, false);
        }

        private bool IsActiveAnimationPlaying()
        {
            return animator.GetCurrentAnimatorStateInfo(0).IsName("Active");
        }

        private bool IsDefaultAnimationPlaying()
        {
            return animator.GetCurrentAnimatorStateInfo(0).IsName("Default");
        }
    }
}
