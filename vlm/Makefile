.PHONY: help test clean
LABS := 01_tensor_engine 02_matrix_operations 03_softmax_activation 04_neural_network 05_image_pixels 06_image_preprocessing 07_convolution 08_patch_embedding 09_text_tokenizer 10_bpe_tokenizer 11_text_embedding 12_scaled_dot_attention 13_multihead_attention 14_transformer 15_tiny_llm 16_vision_transformer 17_tiny_clip 18_vision_projector 19_multimodal_fusion
help:
	@echo "make test (labs 01–19); see tiny_vlm/README.md for project 20"
test:
	@set -e; for d in $(LABS); do $(MAKE) -C $$d test; done
clean:
	@set -e; for d in $(LABS); do $(MAKE) -C $$d clean; done
