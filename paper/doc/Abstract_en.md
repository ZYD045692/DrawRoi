# Design and Implementation of Cross-modal Flood Inundation Area Change Detection System Based on BIT

# Abstract

Flood disaster is one of the most frequent and serious natural disasters worldwide. Rapid and accurate acquisition of flood inundation extent is of great significance for disaster prevention and mitigation. Remote sensing technology has become an important means of large-scale flood monitoring. However, optical images are susceptible to cloud and rain interference, while synthetic aperture radar (SAR) images suffer from noise and geometric distortion, limiting the interpretation accuracy of single-modal data. Combining pre-disaster optical images with post-disaster SAR images to construct a cross-modal change detection scheme represents an important research direction in current flood remote sensing monitoring.

In this design, four change detection models are selected for comparative evaluation, namely FC-EF, DSIFN, HAFF, and BIT. To address the problem that the bitemporal features in the BIT model lack explicit interaction before entering the semantic tokenizer, a bitemporal gating module is inserted between the feature extraction backbone network and the semantic tokenizer, constructing BIT-BGM. This module employs a symmetric bidirectional modulation mechanism based on channel attention, using the global statistics of single-temporal features to generate gating signals, and softly modulating the other temporal feature in the form of residuals, thereby achieving early interactive alignment of optical and SAR features before they enter the Transformer encoder.

Experimental results on the CAU-FLOOD dataset show that BIT-BGM achieves an intersection over union of 82.00%, which is 0.86 percentage points higher than that of the original BIT, with balanced precision and recall, and its performance comprehensively surpasses that of FC-EF, DSIFN, and HAFF. Therefore, BIT-BGM is selected as the inference engine of the system. On this basis, a cross-modal flood inundation extent change detection system with a separated front-end and back-end architecture is designed and implemented. The system adopts a four-layer architecture, supporting core functions such as single detection, batch detection, and review marking, with real-time task status push via WebSocket.
# Keywords
# Flood extraction 
# Change detection
# Cross-modal
# Transformer
# Bitemporal Gating Mechanism
