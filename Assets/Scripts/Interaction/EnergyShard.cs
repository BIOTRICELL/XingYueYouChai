using UnityEngine;
using XingYueYouChai.Player;

namespace XingYueYouChai.Interaction
{
    [RequireComponent(typeof(Animator))]
    public sealed class EnergyShard : MonoBehaviour
    {
        private static readonly int CollectTrigger = Animator.StringToHash("Collect");

        [Header("收集设置")]
        [SerializeField]
        private float energyAmount = 25f;

        [SerializeField]
        private float collectedAnimationDuration = 0.5f;

        private Animator animator;
        private bool hasBeenCollected;

        private void Awake()
        {
            animator = GetComponent<Animator>();
        }

        private void OnTriggerEnter2D(Collider2D other)
        {
            if (hasBeenCollected)
            {
                return;
            }

            PlayerMotor player = other.GetComponentInParent<PlayerMotor>();
            if (player == null)
            {
                return;
            }

            Collect(player);
        }

        private void Collect(PlayerMotor player)
        {
            hasBeenCollected = true;
            player.RestoreGlideEnergy(energyAmount);

            PlayerCollectibles collectibles = player.GetComponent<PlayerCollectibles>();
            collectibles?.AddEnergyShard();

            // 关闭碰撞体，防止收集动画播放期间被重复触发。
            Collider2D[] colliders = GetComponents<Collider2D>();
            foreach (Collider2D itemCollider in colliders)
            {
                itemCollider.enabled = false;
            }

            animator.SetTrigger(CollectTrigger);

            // 等待收集动画播放完毕后，再移除物品。
            Destroy(gameObject, collectedAnimationDuration);
        }
    }
}
