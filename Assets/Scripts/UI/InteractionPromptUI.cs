using UnityEngine;
using UnityEngine.UI;
using XingYueYouChai.Interaction;

namespace XingYueYouChai.UI
{
    /// <summary>
    /// 在最近的可交互对象上方显示 E 键提示。
    /// </summary>
    public sealed class InteractionPromptUI : MonoBehaviour
    {
        [SerializeField] private PlayerInteractor interactor;
        [SerializeField] private RectTransform promptPanel;
        [SerializeField] private Text promptText;
        [SerializeField] private float heightOffset = 1.6f;

        private IInteractable currentTarget;

        private void OnEnable()
        {
            if (interactor == null)
            {
                return;
            }

            interactor.TargetChanged += ShowTarget;
            ShowTarget(interactor.CurrentTarget);
        }

        private void OnDisable()
        {
            if (interactor != null)
            {
                interactor.TargetChanged -= ShowTarget;
            }
        }

        private void LateUpdate()
        {
            if (!(currentTarget is MonoBehaviour target) || target == null || Camera.main == null)
            {
                return;
            }

            Vector3 worldPosition = target.transform.position + Vector3.up * heightOffset;
            promptPanel.position = Camera.main.WorldToScreenPoint(worldPosition);
        }

        private void ShowTarget(IInteractable target)
        {
            currentTarget = target;
            bool shouldShow = target != null && target.CanInteract;
            promptPanel.gameObject.SetActive(shouldShow);

            if (shouldShow && promptText != null)
            {
                promptText.text = target.InteractionPrompt;
            }
        }
    }
}
