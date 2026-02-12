# Part 2: Reasoning-Based Questions

This document contains answers to the reasoning questions about computer vision approaches, debugging strategies, metrics selection, and annotation best practices.

---

## Q1: Choosing the Right Approach

**Question:** You are tasked with identifying whether a product is missing its label on an assembly line. The products are visually similar except for the label. Would you use classification, detection, or segmentation? Why? What would be your fallback if the first approach doesn't work?

**Answer:**

For identifying missing labels on an assembly line, I would start with **object detection** as the primary approach. Detection allows us to not only classify whether a label is present but also localize where it should be on the product, which is crucial for quality control validation. This approach provides bounding box coordinates that can verify if the label is in the correct position, which pure classification cannot do. Detection models like YOLOv8 or Faster R-CNN can be trained to identify "label_present" vs "label_missing" classes while simultaneously providing spatial information about label placement.

If detection underperforms (perhaps due to very small labels or low-contrast printing), my fallback would be **classification combined with region-of-interest (ROI) extraction**. I would first use traditional computer vision techniques (template matching or feature detection) to extract the expected label region from each product image, then apply a binary classifier to that ROI to determine presence or absence. This two-stage approach is more robust to lighting variations and can work with simpler models. As a tertiary option, if labels have complex shapes or irregular boundaries, I might explore **semantic segmentation** to precisely identify label pixels, though this would be computationally more expensive for a real-time assembly line application.

---

## Q2: Debugging a Poorly Performing Model

**Question:** You trained a model on 1000 images, but it performs poorly on new images from the factory. Design a small experiment or checklist to debug the issue. What would you test or visualize?

**Answer:**

To systematically debug this model performance issue, I would design the following experiment checklist with visualizations:

**First, check for data distribution mismatch.** I would visualize sample images from both my training set and the factory deployment using techniques like t-SNE to see if there's a domain shift. I'd specifically examine lighting conditions, camera angles, background clutter, and product orientations between the datasets. If factory images look significantly different (different lighting, angles, or backgrounds), this indicates a train-test distribution mismatch requiring data augmentation or collecting more representative training data.

**Second, analyze failure modes through confusion matrix and error analysis.** I would run the model on a labeled factory test set and create a detailed confusion matrix to identify which classes are being confused. Then, I'd manually inspect the top 20-30 misclassified images to find patterns—are errors concentrated in specific conditions like low light, motion blur, or occluded products? This qualitative analysis often reveals systematic issues that metrics alone cannot show.

**Third, validate model predictions with activation visualizations.** Using Grad-CAM or similar attribution methods, I'd visualize which regions of factory images the model focuses on when making predictions. If the model attends to irrelevant background features instead of the actual label region, this suggests the training data had spurious correlations. Additionally, I'd plot the confidence distribution of predictions—if most factory predictions have very low confidence scores (e.g., all below 0.6), this indicates the model is uncertain, suggesting either insufficient training data diversity or a fundamental model capacity issue requiring architecture changes.

---

## Q3: Accuracy vs Real Risk

**Question:** Your model has 98% accuracy but still misses 1 out of 10 defective products. Is accuracy the right metric in this case? What would you look at instead and why?

**Answer:**

No, **accuracy is absolutely the wrong metric** for this defect detection scenario, and here's why: in manufacturing quality control, defective products are typically rare (class imbalance), so a naive model that predicts "non-defective" for every product might achieve 95%+ accuracy while being completely useless. The fact that the model misses 1 out of 10 defective products (10% false negative rate) could mean catastrophic business consequences—defective products shipped to customers, safety hazards, or regulatory violations—despite the impressive 98% accuracy number.

Instead, I would focus on **recall (sensitivity)** and **precision** as the primary metrics, with particular emphasis on recall for the defective class. In safety-critical manufacturing, missing a defect (false negative) is typically far more costly than a false alarm (false positive), so maximizing recall is paramount. I would aim for at least 99% recall on defective products, even if it means accepting more false positives that can be filtered through secondary human inspection. Additionally, I'd track the **F2-score** (which weighs recall higher than precision) and monitor the **confusion matrix** specifically for the defective class to understand how many true defects we're catching.

Beyond these, I would analyze the **cost-weighted error rate** by assigning real business costs to false negatives (e.g., $1000 per missed defect due to warranty claims, recalls) versus false positives (e.g., $5 per unnecessary manual inspection). This cost-based metric directly aligns with business objectives and helps optimize the decision threshold. Finally, for deployment, I would use **precision-recall curves** and **ROC curves** to select an operating point that minimizes business risk, likely setting a lower confidence threshold (e.g., 0.3 instead of 0.5) to capture more defects at the expense of more false alarms.

---

## Q4: Annotation Edge Cases

**Question:** You're labeling data, but many images contain blurry or partially visible objects. Should these be kept in the dataset? Why or why not? What trade-offs are you considering?

**Answer:**

Yes, **these edge-case images should generally be kept in the dataset**, but with careful consideration of how they're annotated and used. Real-world deployment will inevitably encounter blurry images (due to motion, focus issues) and partial occlusions (objects at frame edges, blocked by other items), so excluding them creates an unrealistic "clean room" training set that leads to brittle models failing on production data. By including these challenging cases, we train the model to be robust to real-world imperfections, improving generalization and reducing deployment surprises.

However, the key trade-off is between **model robustness and label quality**. For partially visible objects, I would label them if at least 30-40% of the object is visible and identifiable, using accurate bounding boxes only around the visible portion (not the imagined full object). For blurry images, if the object class is still discernible by a human annotator, I'd include it; if it's ambiguous even to humans, I'd either exclude it or mark it with a special "uncertain" flag for later filtering. This prevents injecting noisy labels that could confuse the model more than help.

The second major trade-off is **data quantity versus quality**. Including edge cases increases dataset diversity (good for robustness) but may dilute the learning signal if there are too many ambiguous examples. My strategy would be to maintain a balanced dataset: approximately 70% clear, high-quality examples for the model to learn strong features, 20% moderate difficulty cases (slight blur, partial occlusion), and 10% hard edge cases to test robustness. I'd also use data augmentation strategically—applying artificial blur and random cropping to clear images—which gives us controlled edge cases with accurate labels, achieving robustness without compromising label quality in the challenging real-world examples we keep.

---

## Summary

These answers demonstrate critical thinking about:
- **Problem formulation**: Choosing appropriate CV approaches for specific use cases
- **Debugging methodology**: Systematic experimentation and visualization strategies
- **Metric selection**: Understanding business context beyond standard metrics
- **Data quality**: Balancing robustness with label accuracy in real-world scenarios

Each decision involves trade-offs between competing objectives, requiring domain knowledge and practical engineering judgment beyond just algorithmic understanding.
