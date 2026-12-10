using UnityEngine;

namespace XingYueYouChai.NPC
{
    /// <summary>
    /// 三种市民共用的背景游走逻辑。
    /// </summary>
    public sealed class CitizenWanderController : MonoBehaviour
    {
        private static readonly int IsWandering = Animator.StringToHash("IsWandering");

        [Header("游走设置")]
        [SerializeField]
        private float moveSpeed = 0.8f;

        [SerializeField]
        private float wanderDistance = 2.5f;

        [SerializeField]
        private Vector2 idleDuration = new Vector2(1.5f, 4f);

        [SerializeField]
        private Vector2 wanderDuration = new Vector2(2f, 5f);

        [SerializeField]
        private int backgroundSortingOrder = -5;

        private Animator animator;
        private SpriteRenderer spriteRenderer;
        private Rigidbody2D body;
        private float startX;
        private float stateTimer;
        private int moveDirection;
        private bool isWandering;

        private void Awake()
        {
            animator = GetComponent<Animator>();
            spriteRenderer = GetComponent<SpriteRenderer>();
            body = GetComponent<Rigidbody2D>();

            // 市民只是背景角色，不受重力影响，也不会挡住玩家。
            body.bodyType = RigidbodyType2D.Kinematic;
            body.gravityScale = 0f;

            Collider2D citizenCollider = GetComponent<Collider2D>();
            if (citizenCollider != null)
            {
                citizenCollider.enabled = false;
            }

            spriteRenderer.sortingOrder = backgroundSortingOrder;
        }

        private void Start()
        {
            startX = transform.position.x;
            moveDirection = Random.value < 0.5f ? -1 : 1;

            // 三个市民随机从站立或游走开始，避免动作完全同步。
            SetWandering(Random.value >= 0.5f);
        }

        private void FixedUpdate()
        {
            stateTimer -= Time.fixedDeltaTime;
            if (stateTimer <= 0f)
            {
                SetWandering(!isWandering);
            }

            if (!isWandering)
            {
                return;
            }

            Move();
        }

        private void Move()
        {
            float nextX = body.position.x + moveDirection * moveSpeed * Time.fixedDeltaTime;
            float leftEdge = startX - wanderDistance;
            float rightEdge = startX + wanderDistance;

            if (nextX <= leftEdge || nextX >= rightEdge)
            {
                moveDirection *= -1;
                nextX = Mathf.Clamp(nextX, leftEdge, rightEdge);
            }

            body.MovePosition(new Vector2(nextX, body.position.y));
            spriteRenderer.flipX = moveDirection < 0;
        }

        private void SetWandering(bool value)
        {
            isWandering = value;
            animator.SetBool(IsWandering, isWandering);

            if (isWandering)
            {
                moveDirection = Random.value < 0.5f ? -1 : 1;
                stateTimer = Random.Range(wanderDuration.x, wanderDuration.y);
            }
            else
            {
                stateTimer = Random.Range(idleDuration.x, idleDuration.y);
            }
        }

        private void OnDrawGizmosSelected()
        {
            float centerX = Application.isPlaying ? startX : transform.position.x;
            Vector3 left = new Vector3(centerX - wanderDistance, transform.position.y, transform.position.z);
            Vector3 right = new Vector3(centerX + wanderDistance, transform.position.y, transform.position.z);

            Gizmos.color = Color.cyan;
            Gizmos.DrawLine(left, right);
            Gizmos.DrawWireSphere(left, 0.08f);
            Gizmos.DrawWireSphere(right, 0.08f);
        }
    }
}
