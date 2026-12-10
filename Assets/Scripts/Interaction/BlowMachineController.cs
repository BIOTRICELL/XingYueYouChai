using System;
using System.Collections;
using UnityEngine;
using XingYueYouChai.Player;

namespace XingYueYouChai.Interaction
{
    public sealed class BlowMachineController : MonoBehaviour
    {
        private static readonly int IsHeavyWindParameter =
            Animator.StringToHash("IsHeavyWind");

        [Header("状态时间")]
        [SerializeField] private float weakWindDuration = 3f;
        [SerializeField] private float heavyWindDuration = 2f;

        [Header("风力")]
        [SerializeField] private float weakWindSpeed = 7f;
        [SerializeField] private float heavyWindSpeed = 15f;
        [SerializeField] private float liftAcceleration = 30f;

        [Header("视觉对象")]
        [SerializeField] private GameObject weakWindVisual;
        [SerializeField] private GameObject heavyWindVisual;

        [Header("吹风范围")]
        [SerializeField] private CapsuleCollider2D windArea;
        [SerializeField] private Vector2 weakAreaOffset = new Vector2(0f, 4.6f);
        [SerializeField] private Vector2 weakAreaSize = new Vector2(2.3f, 8f);
        [SerializeField] private Vector2 heavyAreaOffset = new Vector2(0f, 13.1f);
        [SerializeField] private Vector2 heavyAreaSize = new Vector2(3.9f, 23.5f);

        [Header("Scene 视图预览")]
        [SerializeField] private bool showWindRange = true;
        [SerializeField] private bool previewHeavyWindRange;
        [SerializeField] private Color weakRangeColor = Color.green;
        [SerializeField] private Color heavyRangeColor = Color.cyan;

        private Animator animator;
        private bool isHeavyWind;

        public bool IsHeavyWind => isHeavyWind;
        public event Action<BlowMachineController, bool> WindStateChanged;

        private void Awake()
        {
            animator = GetComponent<Animator>();
            SetWindState(false);
        }

        private IEnumerator Start()
        {
            while (true)
            {
                yield return new WaitForSeconds(weakWindDuration);
                SetWindState(true);

                yield return new WaitForSeconds(heavyWindDuration);
                SetWindState(false);
            }
        }

        private void SetWindState(bool useHeavyWind)
        {
            isHeavyWind = useHeavyWind;

            // 子物体只负责显示动画，实际吹风始终由同一个风区完成。
            weakWindVisual.SetActive(!isHeavyWind);
            heavyWindVisual.SetActive(isHeavyWind);

            windArea.offset = isHeavyWind ? heavyAreaOffset : weakAreaOffset;
            windArea.size = isHeavyWind ? heavyAreaSize : weakAreaSize;

            animator.SetBool(IsHeavyWindParameter, isHeavyWind);
            WindStateChanged?.Invoke(this, isHeavyWind);
        }

        private void OnTriggerStay2D(Collider2D other)
        {
            // 忽略玩家身上的交互感应 Trigger，避免同一帧重复施加风力。
            if (other.isTrigger)
            {
                return;
            }

            PlayerMotor player = other.GetComponentInParent<PlayerMotor>();
            if (player == null)
            {
                return;
            }

            Vector2 windDirection = transform.up;
            float targetSpeed = isHeavyWind
                ? heavyWindSpeed
                : weakWindSpeed;

            player.SetWind(
                gameObject,
                windDirection,
                targetSpeed,
                liftAcceleration,
                isHeavyWind);
        }

        private void OnTriggerExit2D(Collider2D other)
        {
            if (other.isTrigger)
            {
                return;
            }

            PlayerMotor player = other.GetComponentInParent<PlayerMotor>();
            if (player != null)
            {
                player.ClearWind(gameObject);
            }
        }

        private void OnDrawGizmosSelected()
        {
            if (!showWindRange)
            {
                return;
            }

            bool showHeavyRange = Application.isPlaying
                ? isHeavyWind
                : previewHeavyWindRange;

            Vector2 areaOffset = showHeavyRange
                ? heavyAreaOffset
                : weakAreaOffset;
            Vector2 areaSize = showHeavyRange
                ? heavyAreaSize
                : weakAreaSize;

            Gizmos.color = showHeavyRange
                ? heavyRangeColor
                : weakRangeColor;

            // 使用物体的坐标和缩放绘制，使方框与真实风区保持一致。
            Matrix4x4 previousMatrix = Gizmos.matrix;
            Gizmos.matrix = transform.localToWorldMatrix;
            Gizmos.DrawWireCube(areaOffset, areaSize);
            Gizmos.matrix = previousMatrix;
        }

        private void OnValidate()
        {
            if (Application.isPlaying || windArea == null)
            {
                return;
            }

            // 编辑参数时同步更新碰撞体，方便在 Scene 视图中直接预览。
            windArea.offset = previewHeavyWindRange
                ? heavyAreaOffset
                : weakAreaOffset;
            windArea.size = previewHeavyWindRange
                ? heavyAreaSize
                : weakAreaSize;
        }
    }
}
