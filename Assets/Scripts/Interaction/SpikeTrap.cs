using System;
using System.Collections;
using UnityEngine;

namespace XingYueYouChai.Interaction
{
    public sealed class SpikeTrap : MonoBehaviour
    {
        private static readonly int IsActiveParameter = Animator.StringToHash("IsActive");

        [Header("地刺设置")]
        [SerializeField] private float inactiveDuration = 2f;
        [SerializeField] private float activeDuration = 1f;
        [SerializeField] private Collider2D damageArea;

        private Animator animator;

        public event Action<SpikeTrap> Activated;

        private void Awake()
        {
            animator = GetComponent<Animator>();

            // 游戏开始时，地刺处于收起状态，不产生伤害判定。
            damageArea.enabled = false;
            animator.SetBool(IsActiveParameter, false);
        }

        private IEnumerator Start()
        {
            while (true)
            {
                // 先保持收起状态一段时间。
                yield return new WaitForSeconds(inactiveDuration);

                // 播放伸出动画。伸出完成后，Animator 会进入 Active 状态。
                animator.SetBool(IsActiveParameter, true);
                Activated?.Invoke(this);
                yield return new WaitUntil(IsActiveAnimationPlaying);

                // 地刺完全伸出时开启伤害判定，并停留指定时间。
                damageArea.enabled = true;
                yield return new WaitForSeconds(activeDuration);

                // 关闭伤害判定，然后播放缩回动画。
                damageArea.enabled = false;
                animator.SetBool(IsActiveParameter, false);
                yield return new WaitUntil(IsDefaultAnimationPlaying);
            }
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
