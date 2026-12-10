using UnityEngine;
using UnityEngine.Events;

namespace XingYueYouChai.Interaction
{
    public sealed class BasicInteractable : MonoBehaviour, IInteractable
    {
        [SerializeField]
        private string interactionPrompt = "互动";

        [SerializeField]
        private bool oneShot;

        [SerializeField]
        private UnityEvent onInteract;

        private bool hasInteracted;

        public bool CanInteract => !oneShot || !hasInteracted;
        public string InteractionPrompt => interactionPrompt;

        public void Interact(PlayerInteractor interactor)
        {
            if (!CanInteract)
            {
                return;
            }

            hasInteracted = true;

            // 具体交互效果可以直接在 Inspector 的 On Interact 事件中配置。
            onInteract?.Invoke();
            Debug.Log($"[Interaction] {interactor.name} interacted with {name}.", this);
        }

        private void OnDrawGizmos()
        {
            Gizmos.color = new Color(1f, 0.72f, 0.2f, 0.85f);
            Gizmos.DrawWireSphere(transform.position, 0.35f);
        }
    }
}
