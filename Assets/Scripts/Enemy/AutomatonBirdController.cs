using System;
using UnityEngine;
using XingYueYouChai.Player;

namespace XingYueYouChai.Enemy
{
    public sealed class AutomatonBirdController : MonoBehaviour
    {
        private enum BirdState
        {
            Patrol,
            Alert,
            Chase,
            Attack
        }

        [Header("巡逻")]
        [SerializeField] private float patrolDistance = 6f;
        [SerializeField] private float patrolSpeed = 2f;

        [Header("发现玩家")]
        [SerializeField] private LayerMask playerLayer;
        [SerializeField] private float alertRadius = 6f;
        [SerializeField] private float alertDuration = 0.75f;
        [SerializeField] private float chaseSpeed = 3.5f;
        [SerializeField] private float losePlayerDelay = 3f;

        [Header("攻击")]
        [SerializeField] private float attackRadius = 2.2f;
        [SerializeField] private float attackSpeed = 8f;
        [SerializeField] private float attackAnimationDuration = 0.4f;
        [SerializeField] private float attackHitDuration = 0.12f;
        [SerializeField] private float attackCooldown = 2f;
        [SerializeField] private Collider2D attackCollider;

        private static readonly int StateParameter = Animator.StringToHash("State");

        private Rigidbody2D body;
        private Animator animator;
        private SpriteRenderer spriteRenderer;

        private BirdState currentState;
        private Vector2 patrolLeftPoint;
        private Vector2 patrolRightPoint;
        private Vector2 patrolTarget;
        private Vector2 lastKnownPlayerPosition;
        private Vector2 attackTarget;

        private float stateTimer;
        private float lostPlayerTimer;
        private float attackCooldownTimer;
        private float attackFinalFrameTimer;
        private bool reachedAttackTarget;

        public bool IsAlerted => currentState == BirdState.Alert;

        public event Action<bool> AlertChanged;
        public event Action<AutomatonBirdController> AttackStarted;

        private void Awake()
        {
            body = GetComponent<Rigidbody2D>();
            animator = GetComponent<Animator>();
            spriteRenderer = GetComponent<SpriteRenderer>();

            Vector2 startPosition = transform.position;
            float halfDistance = patrolDistance * 0.5f;
            patrolLeftPoint = startPosition + Vector2.left * halfDistance;
            patrolRightPoint = startPosition + Vector2.right * halfDistance;
            patrolTarget = patrolRightPoint;

            if (attackCollider != null)
            {
                attackCollider.enabled = false;
            }

            ChangeState(BirdState.Patrol);
        }

        private void FixedUpdate()
        {
            if (attackCooldownTimer > 0f)
            {
                attackCooldownTimer -= Time.fixedDeltaTime;
            }

            switch (currentState)
            {
                case BirdState.Patrol:
                    UpdatePatrol();
                    break;

                case BirdState.Alert:
                    UpdateAlert();
                    break;

                case BirdState.Chase:
                    UpdateChase();
                    break;

                case BirdState.Attack:
                    UpdateAttack();
                    break;
            }
        }

        private void UpdatePatrol()
        {
            MoveTowards(patrolTarget, patrolSpeed);

            if (Vector2.Distance(body.position, patrolTarget) < 0.05f)
            {
                patrolTarget = patrolTarget == patrolRightPoint
                    ? patrolLeftPoint
                    : patrolRightPoint;
            }

            Transform player = FindPlayer(alertRadius);
            if (player == null)
            {
                return;
            }

            lastKnownPlayerPosition = player.position;
            ChangeState(BirdState.Alert);
        }

        private void UpdateAlert()
        {
            // 警觉动画播放期间停止移动，但仍会记录玩家的最新位置。
            stateTimer += Time.fixedDeltaTime;

            Transform player = FindPlayer(alertRadius);
            if (player != null)
            {
                lastKnownPlayerPosition = player.position;
            }

            if (stateTimer >= alertDuration)
            {
                ChangeState(BirdState.Chase);
            }
        }

        private void UpdateChase()
        {
            Transform player = FindPlayer(alertRadius);

            if (player != null)
            {
                lastKnownPlayerPosition = player.position;
                lostPlayerTimer = 0f;
            }
            else
            {
                lostPlayerTimer += Time.fixedDeltaTime;

                if (lostPlayerTimer >= losePlayerDelay)
                {
                    ChangeState(BirdState.Patrol);
                    return;
                }
            }

            MoveTowards(lastKnownPlayerPosition, chaseSpeed);

            if (attackCooldownTimer > 0f)
            {
                return;
            }

            Transform attackPlayer = FindPlayer(attackRadius);
            if (attackPlayer != null)
            {
                StartAttack(attackPlayer.position);
            }
        }

        private void StartAttack(Vector2 playerPosition)
        {
            // 锁定触发攻击这一刻的玩家位置，之后不再修正攻击方向。
            attackTarget = playerPosition;
            reachedAttackTarget = false;
            attackFinalFrameTimer = 0f;
            ChangeState(BirdState.Attack);
            AttackStarted?.Invoke(this);
        }

        private void UpdateAttack()
        {
            stateTimer += Time.fixedDeltaTime;

            if (!reachedAttackTarget)
            {
                MoveTowards(attackTarget, attackSpeed);
                reachedAttackTarget = Vector2.Distance(body.position, attackTarget) < 0.05f;
            }

            // Attack 片段不循环。到达最后一帧后开启攻击碰撞体，
            // 并保持最后一帧，直到位移也已经结束。
            if (stateTimer >= attackAnimationDuration)
            {
                if (attackCollider != null)
                {
                    attackCollider.enabled = true;
                }

                attackFinalFrameTimer += Time.fixedDeltaTime;
            }

            bool finalFrameFinished = attackFinalFrameTimer >= attackHitDuration;
            if (reachedAttackTarget && finalFrameFinished)
            {
                FinishAttack();
            }
        }

        private void FinishAttack()
        {
            if (attackCollider != null)
            {
                attackCollider.enabled = false;
            }

            attackCooldownTimer = attackCooldown;
            ChangeState(BirdState.Chase);
        }

        private Transform FindPlayer(float radius)
        {
            Collider2D[] colliders = Physics2D.OverlapCircleAll(
                body.position,
                radius,
                playerLayer);

            foreach (Collider2D itemCollider in colliders)
            {
                PlayerMotor player = itemCollider.GetComponentInParent<PlayerMotor>();
                if (player != null)
                {
                    return player.transform;
                }
            }

            return null;
        }

        private void MoveTowards(Vector2 target, float speed)
        {
            Vector2 nextPosition = Vector2.MoveTowards(
                body.position,
                target,
                speed * Time.fixedDeltaTime);

            FaceDirection(nextPosition.x - body.position.x);
            body.MovePosition(nextPosition);
        }

        private void FaceDirection(float horizontalDirection)
        {
            if (Mathf.Abs(horizontalDirection) < 0.01f)
            {
                return;
            }

            spriteRenderer.flipX = horizontalDirection < 0f;
        }

        private void ChangeState(BirdState newState)
        {
            bool wasAlerted = IsAlerted;
            currentState = newState;
            stateTimer = 0f;

            if (newState != BirdState.Chase)
            {
                lostPlayerTimer = 0f;
            }

            animator.SetInteger(StateParameter, (int)newState);

            if (wasAlerted != IsAlerted)
            {
                AlertChanged?.Invoke(IsAlerted);
            }
        }

        private void OnDisable()
        {
            if (attackCollider != null)
            {
                attackCollider.enabled = false;
            }

            AlertChanged?.Invoke(false);
        }

        private void OnDrawGizmosSelected()
        {
            Gizmos.color = Color.yellow;
            Gizmos.DrawWireSphere(transform.position, alertRadius);

            Gizmos.color = Color.red;
            Gizmos.DrawWireSphere(transform.position, attackRadius);

            Gizmos.color = Color.cyan;
            Vector3 left = transform.position + Vector3.left * patrolDistance * 0.5f;
            Vector3 right = transform.position + Vector3.right * patrolDistance * 0.5f;
            Gizmos.DrawLine(left, right);
        }
    }
}
