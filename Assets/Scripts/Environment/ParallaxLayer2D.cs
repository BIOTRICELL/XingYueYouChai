using System.Collections.Generic;
using UnityEngine;

namespace XingYueYouChai.Environment
{
    /// <summary>Moves a background layer with the final position of the gameplay camera.</summary>
    [DefaultExecutionOrder(10000)]
    [RequireComponent(typeof(SpriteRenderer))]
    public sealed class ParallaxLayer2D : MonoBehaviour
    {
        [SerializeField] private Camera targetCamera;
        [SerializeField, Range(0f, 1f)] private float horizontalFollow = 0.8f;
        [SerializeField, Range(0f, 1f)] private float verticalFollow = 0.8f;
        [SerializeField] private bool keepViewportCovered;
        [SerializeField] private bool loopHorizontally;

        private readonly List<SpriteRenderer> repeatingSprites = new List<SpriteRenderer>();
        private SpriteRenderer spriteRenderer;
        private Vector3 startingLayerPosition;
        private Vector3 startingCameraPosition;
        private bool startingFlipX;
        private bool initialized;

        private void OnEnable()
        {
            spriteRenderer = GetComponent<SpriteRenderer>();
            initialized = false;
        }

        private void LateUpdate()
        {
            if (targetCamera == null)
                targetCamera = Camera.main;
            if (targetCamera == null)
                return;

            // The first LateUpdate runs after Cinemachine has positioned the real camera.
            if (!initialized)
            {
                startingLayerPosition = transform.position;
                startingCameraPosition = targetCamera.transform.position;
                startingFlipX = spriteRenderer.flipX;
                initialized = true;
            }

            Vector3 cameraMovement = targetCamera.transform.position - startingCameraPosition;
            Vector3 nextPosition = startingLayerPosition + new Vector3(
                cameraMovement.x * horizontalFollow,
                cameraMovement.y * verticalFollow,
                0f);

            if (keepViewportCovered && targetCamera.orthographic && spriteRenderer.sprite != null)
            {
                // Keep the opaque sky behind the whole viewport at the ends of the level.
                Vector3 halfSprite = spriteRenderer.bounds.extents;
                float halfHeight = targetCamera.orthographicSize;
                float halfWidth = halfHeight * targetCamera.aspect;
                Vector3 cameraPosition = targetCamera.transform.position;
                nextPosition.x = ClampForCoverage(nextPosition.x, cameraPosition.x, halfWidth, halfSprite.x);
                nextPosition.y = ClampForCoverage(nextPosition.y, cameraPosition.y, halfHeight, halfSprite.y);
            }

            if (loopHorizontally && targetCamera.orthographic && spriteRenderer.sprite != null)
            {
                PlaceRepeatingSprites(nextPosition);
                return;
            }

            transform.position = nextPosition;
        }

        private void PlaceRepeatingSprites(Vector3 anchor)
        {
            float width = spriteRenderer.bounds.size.x;
            if (width <= 0f)
                return;

            float cameraX = targetCamera.transform.position.x;
            float halfView = targetCamera.orthographicSize * targetCamera.aspect;
            int firstTile = Mathf.FloorToInt((cameraX - halfView - anchor.x) / width + 0.5f) - 1;
            int tileCount = Mathf.CeilToInt(2f * halfView / width) + 3;

            // Alternate mirrored copies so the supplied cloud texture meets the same edge
            // at every seam. Derive the tile index from position to handle either direction.
            while (repeatingSprites.Count < tileCount - 1)
            {
                var tile = new GameObject("Cloud Repeat", typeof(SpriteRenderer));
                tile.transform.SetParent(transform, false);
                var renderer = tile.GetComponent<SpriteRenderer>();
                renderer.sprite = spriteRenderer.sprite;
                renderer.sharedMaterial = spriteRenderer.sharedMaterial;
                renderer.color = spriteRenderer.color;
                renderer.sortingLayerID = spriteRenderer.sortingLayerID;
                renderer.sortingOrder = spriteRenderer.sortingOrder;
                renderer.flipY = spriteRenderer.flipY;
                repeatingSprites.Add(renderer);
            }

            transform.position = anchor + Vector3.right * (firstTile * width);
            spriteRenderer.flipX = startingFlipX ^ ((firstTile & 1) != 0);
            for (int i = 0; i < repeatingSprites.Count; i++)
            {
                SpriteRenderer tile = repeatingSprites[i];
                tile.enabled = i < tileCount - 1;
                tile.transform.position = transform.position + Vector3.right * ((i + 1) * width);
                tile.flipX = startingFlipX ^ (((firstTile + i + 1) & 1) != 0);
            }
        }

        private void OnDisable()
        {
            if (!initialized || !loopHorizontally)
                return;

            transform.position = startingLayerPosition;
            spriteRenderer.flipX = startingFlipX;
            foreach (SpriteRenderer tile in repeatingSprites)
                tile.enabled = false;
        }

        private static float ClampForCoverage(float wanted, float cameraCenter, float halfView, float halfSprite)
        {
            if (halfSprite <= halfView)
                return cameraCenter;

            return Mathf.Clamp(wanted,
                cameraCenter + halfView - halfSprite,
                cameraCenter - halfView + halfSprite);
        }
    }
}
