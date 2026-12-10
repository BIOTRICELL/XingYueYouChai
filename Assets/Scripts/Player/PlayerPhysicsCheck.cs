using UnityEngine;

namespace XingYueYouChai.Player
{
    /// <summary>
    /// 检测角色脚下是否接触地面。
    /// </summary>
    public sealed class PlayerPhysicsCheck : MonoBehaviour
    {
        [Header("地面检测")]
        [SerializeField]
        private Vector2 groundOffset = new Vector2(0.1f, 0.02f);

        [SerializeField]
        private float groundRadius = 0.16f;

        [SerializeField]
        private LayerMask groundLayers;

        public bool IsGrounded { get; private set; }

        private void FixedUpdate()
        {
            // 检查角色脚下的小圆形区域内是否存在地面碰撞体。
            Vector2 point = (Vector2)transform.position + groundOffset;
            IsGrounded = Physics2D.OverlapCircle(point, groundRadius, groundLayers) != null;
        }

        private void OnDrawGizmosSelected()
        {
            // 选中角色时显示检测范围，便于在 Scene 窗口中调整。
            Gizmos.color = IsGrounded ? Color.green : Color.yellow;
            Gizmos.DrawWireSphere((Vector2)transform.position + groundOffset, groundRadius);
        }
    }
}
