using System;
using UnityEngine;

namespace XingYueYouChai.Interaction
{
    public sealed class Mailbox : MonoBehaviour, IInteractable
    {
        private static readonly int Deliver = Animator.StringToHash("Deliver");

        private Animator animator;
        private bool hasDelivered;

        public bool CanInteract => !hasDelivered;
        public string InteractionPrompt => "投递";

        public event Action<Mailbox> Delivered;

        private void Awake()
        {
            animator = GetComponent<Animator>();
        }

        public void Interact(PlayerInteractor interactor)
        {
            if (!CanInteract)
            {
                return;
            }

            hasDelivered = true;
            animator.SetTrigger(Deliver);
            interactor.PlayDeliveryAnimation();
            Delivered?.Invoke(this);
        }
    }
}
