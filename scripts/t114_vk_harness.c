/* T-114: offscreen Vulkan harness that runs a fragment SPIR-V module unchanged on a software
 * Vulkan device (Mesa lavapipe or SwiftShader) over a 1-pixel-per-input texture.
 *
 * It contains no game bytes. The fragment module is read from a file at run time (the Uber grade
 * fragment lives only in git-ignored workspace/, AGENTS.md rule 2). The vertex stage is the
 * harness's own full-screen triangle (GLSL in scripts/t114_gpu_check.py).
 *
 * Bindings follow the module's own decorations (E-0500 program 0): set 0 binding 0 = combined
 * image sampler (scene input), set 1 binding 0 = uniform block (std140 bytes supplied as a file).
 *
 *   cc -O2 -o workspace/t114/vkh scripts/t114_vk_harness.c -lvulkan
 *   vkh vert.spv frag.spv in.f32 ubo.bin N FORMAT out.bin
 *     in.f32: N x RGBA float32 texels (RGBA32F texture, nearest, texel centres)
 *     FORMAT: f32 (R32G32B32A32_SFLOAT target) or u8 (R8G8B8A8_UNORM target)
 *     out.bin: N x RGBA float32 or uint8, as rendered
 * Prints the device name, driver name/info and API version to stderr.
 */
#include <vulkan/vulkan.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define CK(x) do { VkResult r_ = (x); if (r_ != VK_SUCCESS) { fprintf(stderr, "%s failed: %d (line %d)\n", #x, r_, __LINE__); exit(1); } } while (0)

static void *slurp(const char *p, size_t *n) {
    FILE *f = fopen(p, "rb"); if (!f) { perror(p); exit(1); }
    fseek(f, 0, SEEK_END); *n = (size_t)ftell(f); fseek(f, 0, SEEK_SET);
    void *b = malloc(*n ? *n : 1); if (fread(b, 1, *n, f) != *n) { perror(p); exit(1); }
    fclose(f); return b;
}

static VkPhysicalDeviceMemoryProperties mp;
static uint32_t memtype(uint32_t bits, VkMemoryPropertyFlags want) {
    for (uint32_t i = 0; i < mp.memoryTypeCount; i++)
        if ((bits & (1u << i)) && (mp.memoryTypes[i].propertyFlags & want) == want) return i;
    fprintf(stderr, "no memory type\n"); exit(1);
}

static VkDevice dev;
static void mkbuf(VkDeviceSize sz, VkBufferUsageFlags use, VkBuffer *b, VkDeviceMemory *m) {
    VkBufferCreateInfo bi = {VK_STRUCTURE_TYPE_BUFFER_CREATE_INFO, 0, 0, sz, use, VK_SHARING_MODE_EXCLUSIVE};
    CK(vkCreateBuffer(dev, &bi, 0, b));
    VkMemoryRequirements r; vkGetBufferMemoryRequirements(dev, *b, &r);
    VkMemoryAllocateInfo ai = {VK_STRUCTURE_TYPE_MEMORY_ALLOCATE_INFO, 0, r.size,
        memtype(r.memoryTypeBits, VK_MEMORY_PROPERTY_HOST_VISIBLE_BIT | VK_MEMORY_PROPERTY_HOST_COHERENT_BIT)};
    CK(vkAllocateMemory(dev, &ai, 0, m)); CK(vkBindBufferMemory(dev, *b, *m, 0));
}
static void mkimg(uint32_t w, VkFormat fmt, VkImageUsageFlags use, VkImage *im, VkDeviceMemory *m, VkImageView *v) {
    VkImageCreateInfo ii = {VK_STRUCTURE_TYPE_IMAGE_CREATE_INFO, 0, 0, VK_IMAGE_TYPE_2D, fmt, {w, 1, 1}, 1, 1,
        VK_SAMPLE_COUNT_1_BIT, VK_IMAGE_TILING_OPTIMAL, use, VK_SHARING_MODE_EXCLUSIVE, 0, 0, VK_IMAGE_LAYOUT_UNDEFINED};
    CK(vkCreateImage(dev, &ii, 0, im));
    VkMemoryRequirements r; vkGetImageMemoryRequirements(dev, *im, &r);
    VkMemoryAllocateInfo ai = {VK_STRUCTURE_TYPE_MEMORY_ALLOCATE_INFO, 0, r.size, memtype(r.memoryTypeBits, 0)};
    CK(vkAllocateMemory(dev, &ai, 0, m)); CK(vkBindImageMemory(dev, *im, *m, 0));
    VkImageViewCreateInfo vi = {VK_STRUCTURE_TYPE_IMAGE_VIEW_CREATE_INFO, 0, 0, *im, VK_IMAGE_VIEW_TYPE_2D, fmt, {0},
        {VK_IMAGE_ASPECT_COLOR_BIT, 0, 1, 0, 1}};
    CK(vkCreateImageView(dev, &vi, 0, v));
}
static void barrier(VkCommandBuffer cb, VkImage im, VkImageLayout from, VkImageLayout to,
                    VkAccessFlags sa, VkAccessFlags da, VkPipelineStageFlags ss, VkPipelineStageFlags ds) {
    VkImageMemoryBarrier b = {VK_STRUCTURE_TYPE_IMAGE_MEMORY_BARRIER, 0, sa, da, from, to,
        VK_QUEUE_FAMILY_IGNORED, VK_QUEUE_FAMILY_IGNORED, im, {VK_IMAGE_ASPECT_COLOR_BIT, 0, 1, 0, 1}};
    vkCmdPipelineBarrier(cb, ss, ds, 0, 0, 0, 0, 0, 1, &b);
}

int main(int argc, char **argv) {
    if (argc != 8) { fprintf(stderr, "usage: %s vert.spv frag.spv in.f32 ubo.bin N f32|u8 out.bin\n", argv[0]); return 2; }
    size_t vn, fn, inn, un;
    uint32_t *vs = slurp(argv[1], &vn), *fs = slurp(argv[2], &fn);
    float *inp = slurp(argv[3], &inn); void *ubo = slurp(argv[4], &un);
    uint32_t N = (uint32_t)atoi(argv[5]);
    int u8 = !strcmp(argv[6], "u8");
    VkFormat ofmt = u8 ? VK_FORMAT_R8G8B8A8_UNORM : VK_FORMAT_R32G32B32A32_SFLOAT;
    size_t opx = u8 ? 4 : 16;
    if (inn != (size_t)N * 16) { fprintf(stderr, "input size mismatch\n"); return 2; }

    VkApplicationInfo app = {VK_STRUCTURE_TYPE_APPLICATION_INFO, 0, "t114", 1, 0, 0, VK_API_VERSION_1_1};
    VkInstanceCreateInfo ici = {VK_STRUCTURE_TYPE_INSTANCE_CREATE_INFO, 0, 0, &app};
    VkInstance inst; CK(vkCreateInstance(&ici, 0, &inst));
    uint32_t np = 0; vkEnumeratePhysicalDevices(inst, &np, 0);
    if (!np) { fprintf(stderr, "no Vulkan device\n"); return 1; }
    VkPhysicalDevice pds[8]; if (np > 8) np = 8; vkEnumeratePhysicalDevices(inst, &np, pds);
    VkPhysicalDevice pd = pds[0];
    VkPhysicalDeviceDriverProperties drv = {VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_DRIVER_PROPERTIES};
    VkPhysicalDeviceProperties2 p2 = {VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_PROPERTIES_2, &drv};
    vkGetPhysicalDeviceProperties2(pd, &p2);
    fprintf(stderr, "device=%s driver=%s info=%s api=%u.%u.%u type=%d\n", p2.properties.deviceName, drv.driverName,
            drv.driverInfo, VK_VERSION_MAJOR(p2.properties.apiVersion), VK_VERSION_MINOR(p2.properties.apiVersion),
            VK_VERSION_PATCH(p2.properties.apiVersion), p2.properties.deviceType);
    vkGetPhysicalDeviceMemoryProperties(pd, &mp);
    uint32_t nq = 0; vkGetPhysicalDeviceQueueFamilyProperties(pd, &nq, 0);
    VkQueueFamilyProperties qf[16]; if (nq > 16) nq = 16; vkGetPhysicalDeviceQueueFamilyProperties(pd, &nq, qf);
    uint32_t q = 0; while (q < nq && !(qf[q].queueFlags & VK_QUEUE_GRAPHICS_BIT)) q++;
    float pri = 1.0f;
    VkDeviceQueueCreateInfo qci = {VK_STRUCTURE_TYPE_DEVICE_QUEUE_CREATE_INFO, 0, 0, q, 1, &pri};
    VkDeviceCreateInfo dci = {VK_STRUCTURE_TYPE_DEVICE_CREATE_INFO, 0, 0, 1, &qci};
    CK(vkCreateDevice(pd, &dci, 0, &dev));
    VkQueue queue; vkGetDeviceQueue(dev, q, 0, &queue);

    /* resources */
    VkImage tex, rt; VkDeviceMemory texm, rtm; VkImageView texv, rtv;
    mkimg(N, VK_FORMAT_R32G32B32A32_SFLOAT, VK_IMAGE_USAGE_SAMPLED_BIT | VK_IMAGE_USAGE_TRANSFER_DST_BIT, &tex, &texm, &texv);
    mkimg(N, ofmt, VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | VK_IMAGE_USAGE_TRANSFER_SRC_BIT, &rt, &rtm, &rtv);
    VkBuffer up, ub, down; VkDeviceMemory upm, ubm, downm; void *ptr;
    mkbuf(inn, VK_BUFFER_USAGE_TRANSFER_SRC_BIT, &up, &upm);
    CK(vkMapMemory(dev, upm, 0, inn, 0, &ptr)); memcpy(ptr, inp, inn); vkUnmapMemory(dev, upm);
    mkbuf(un, VK_BUFFER_USAGE_UNIFORM_BUFFER_BIT, &ub, &ubm);
    CK(vkMapMemory(dev, ubm, 0, un, 0, &ptr)); memcpy(ptr, ubo, un); vkUnmapMemory(dev, ubm);
    mkbuf((VkDeviceSize)N * opx, VK_BUFFER_USAGE_TRANSFER_DST_BIT, &down, &downm);
    VkSamplerCreateInfo sci = {VK_STRUCTURE_TYPE_SAMPLER_CREATE_INFO, 0, 0, VK_FILTER_NEAREST, VK_FILTER_NEAREST,
        VK_SAMPLER_MIPMAP_MODE_NEAREST, VK_SAMPLER_ADDRESS_MODE_CLAMP_TO_EDGE, VK_SAMPLER_ADDRESS_MODE_CLAMP_TO_EDGE,
        VK_SAMPLER_ADDRESS_MODE_CLAMP_TO_EDGE};
    VkSampler smp; CK(vkCreateSampler(dev, &sci, 0, &smp));

    /* descriptors: set 0 = sampler, set 1 = uniform block */
    VkDescriptorSetLayoutBinding b0 = {0, VK_DESCRIPTOR_TYPE_COMBINED_IMAGE_SAMPLER, 1, VK_SHADER_STAGE_FRAGMENT_BIT};
    VkDescriptorSetLayoutBinding b1 = {0, VK_DESCRIPTOR_TYPE_UNIFORM_BUFFER, 1, VK_SHADER_STAGE_FRAGMENT_BIT};
    VkDescriptorSetLayoutCreateInfo l0 = {VK_STRUCTURE_TYPE_DESCRIPTOR_SET_LAYOUT_CREATE_INFO, 0, 0, 1, &b0};
    VkDescriptorSetLayoutCreateInfo l1 = {VK_STRUCTURE_TYPE_DESCRIPTOR_SET_LAYOUT_CREATE_INFO, 0, 0, 1, &b1};
    VkDescriptorSetLayout dsl[2]; CK(vkCreateDescriptorSetLayout(dev, &l0, 0, &dsl[0])); CK(vkCreateDescriptorSetLayout(dev, &l1, 0, &dsl[1]));
    VkDescriptorPoolSize ps[2] = {{VK_DESCRIPTOR_TYPE_COMBINED_IMAGE_SAMPLER, 1}, {VK_DESCRIPTOR_TYPE_UNIFORM_BUFFER, 1}};
    VkDescriptorPoolCreateInfo dpi = {VK_STRUCTURE_TYPE_DESCRIPTOR_POOL_CREATE_INFO, 0, 0, 2, 2, ps};
    VkDescriptorPool pool; CK(vkCreateDescriptorPool(dev, &dpi, 0, &pool));
    VkDescriptorSetAllocateInfo dai = {VK_STRUCTURE_TYPE_DESCRIPTOR_SET_ALLOCATE_INFO, 0, pool, 2, dsl};
    VkDescriptorSet ds[2]; CK(vkAllocateDescriptorSets(dev, &dai, ds));
    VkDescriptorImageInfo dii = {smp, texv, VK_IMAGE_LAYOUT_SHADER_READ_ONLY_OPTIMAL};
    VkDescriptorBufferInfo dbi = {ub, 0, un};
    VkWriteDescriptorSet w[2] = {
        {VK_STRUCTURE_TYPE_WRITE_DESCRIPTOR_SET, 0, ds[0], 0, 0, 1, VK_DESCRIPTOR_TYPE_COMBINED_IMAGE_SAMPLER, &dii},
        {VK_STRUCTURE_TYPE_WRITE_DESCRIPTOR_SET, 0, ds[1], 0, 0, 1, VK_DESCRIPTOR_TYPE_UNIFORM_BUFFER, 0, &dbi}};
    vkUpdateDescriptorSets(dev, 2, w, 0, 0);

    /* render pass + pipeline */
    VkAttachmentDescription ad = {0, ofmt, VK_SAMPLE_COUNT_1_BIT, VK_ATTACHMENT_LOAD_OP_CLEAR, VK_ATTACHMENT_STORE_OP_STORE,
        VK_ATTACHMENT_LOAD_OP_DONT_CARE, VK_ATTACHMENT_STORE_OP_DONT_CARE, VK_IMAGE_LAYOUT_UNDEFINED, VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL};
    VkAttachmentReference ar = {0, VK_IMAGE_LAYOUT_COLOR_ATTACHMENT_OPTIMAL};
    VkSubpassDescription sd = {0, VK_PIPELINE_BIND_POINT_GRAPHICS, 0, 0, 1, &ar};
    VkRenderPassCreateInfo rpi = {VK_STRUCTURE_TYPE_RENDER_PASS_CREATE_INFO, 0, 0, 1, &ad, 1, &sd};
    VkRenderPass rp; CK(vkCreateRenderPass(dev, &rpi, 0, &rp));
    VkFramebufferCreateInfo fbi = {VK_STRUCTURE_TYPE_FRAMEBUFFER_CREATE_INFO, 0, 0, rp, 1, &rtv, N, 1, 1};
    VkFramebuffer fb; CK(vkCreateFramebuffer(dev, &fbi, 0, &fb));
    VkShaderModuleCreateInfo vmi = {VK_STRUCTURE_TYPE_SHADER_MODULE_CREATE_INFO, 0, 0, vn, vs};
    VkShaderModuleCreateInfo fmi = {VK_STRUCTURE_TYPE_SHADER_MODULE_CREATE_INFO, 0, 0, fn, fs};
    VkShaderModule vm, fm; CK(vkCreateShaderModule(dev, &vmi, 0, &vm)); CK(vkCreateShaderModule(dev, &fmi, 0, &fm));
    VkPipelineShaderStageCreateInfo st[2] = {
        {VK_STRUCTURE_TYPE_PIPELINE_SHADER_STAGE_CREATE_INFO, 0, 0, VK_SHADER_STAGE_VERTEX_BIT, vm, "main"},
        {VK_STRUCTURE_TYPE_PIPELINE_SHADER_STAGE_CREATE_INFO, 0, 0, VK_SHADER_STAGE_FRAGMENT_BIT, fm, "main"}};
    VkPipelineVertexInputStateCreateInfo vi = {VK_STRUCTURE_TYPE_PIPELINE_VERTEX_INPUT_STATE_CREATE_INFO};
    VkPipelineInputAssemblyStateCreateInfo ia = {VK_STRUCTURE_TYPE_PIPELINE_INPUT_ASSEMBLY_STATE_CREATE_INFO, 0, 0, VK_PRIMITIVE_TOPOLOGY_TRIANGLE_LIST};
    VkViewport vp = {0, 0, (float)N, 1, 0, 1}; VkRect2D sc = {{0, 0}, {N, 1}};
    VkPipelineViewportStateCreateInfo vps = {VK_STRUCTURE_TYPE_PIPELINE_VIEWPORT_STATE_CREATE_INFO, 0, 0, 1, &vp, 1, &sc};
    VkPipelineRasterizationStateCreateInfo rs = {VK_STRUCTURE_TYPE_PIPELINE_RASTERIZATION_STATE_CREATE_INFO, 0, 0, 0, 0,
        VK_POLYGON_MODE_FILL, VK_CULL_MODE_NONE, VK_FRONT_FACE_COUNTER_CLOCKWISE, 0, 0, 0, 0, 1.0f};
    VkPipelineMultisampleStateCreateInfo ms = {VK_STRUCTURE_TYPE_PIPELINE_MULTISAMPLE_STATE_CREATE_INFO, 0, 0, VK_SAMPLE_COUNT_1_BIT};
    VkPipelineColorBlendAttachmentState cba = {0}; cba.colorWriteMask = 0xF;
    VkPipelineColorBlendStateCreateInfo cb = {VK_STRUCTURE_TYPE_PIPELINE_COLOR_BLEND_STATE_CREATE_INFO, 0, 0, 0, 0, 1, &cba};
    VkPipelineLayoutCreateInfo pli = {VK_STRUCTURE_TYPE_PIPELINE_LAYOUT_CREATE_INFO, 0, 0, 2, dsl};
    VkPipelineLayout pl; CK(vkCreatePipelineLayout(dev, &pli, 0, &pl));
    VkGraphicsPipelineCreateInfo gpi = {VK_STRUCTURE_TYPE_GRAPHICS_PIPELINE_CREATE_INFO, 0, 0, 2, st, &vi, &ia, 0, &vps, &rs, &ms, 0, &cb, 0, pl, rp, 0};
    VkPipeline pipe; CK(vkCreateGraphicsPipelines(dev, 0, 1, &gpi, 0, &pipe));

    /* record */
    VkCommandPoolCreateInfo cpi = {VK_STRUCTURE_TYPE_COMMAND_POOL_CREATE_INFO, 0, 0, q};
    VkCommandPool cp; CK(vkCreateCommandPool(dev, &cpi, 0, &cp));
    VkCommandBufferAllocateInfo cai = {VK_STRUCTURE_TYPE_COMMAND_BUFFER_ALLOCATE_INFO, 0, cp, VK_COMMAND_BUFFER_LEVEL_PRIMARY, 1};
    VkCommandBuffer c; CK(vkAllocateCommandBuffers(dev, &cai, &c));
    VkCommandBufferBeginInfo cbi = {VK_STRUCTURE_TYPE_COMMAND_BUFFER_BEGIN_INFO};
    CK(vkBeginCommandBuffer(c, &cbi));
    barrier(c, tex, VK_IMAGE_LAYOUT_UNDEFINED, VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL, 0, VK_ACCESS_TRANSFER_WRITE_BIT,
            VK_PIPELINE_STAGE_TOP_OF_PIPE_BIT, VK_PIPELINE_STAGE_TRANSFER_BIT);
    VkBufferImageCopy bic = {0, 0, 0, {VK_IMAGE_ASPECT_COLOR_BIT, 0, 0, 1}, {0, 0, 0}, {N, 1, 1}};
    vkCmdCopyBufferToImage(c, up, tex, VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL, 1, &bic);
    barrier(c, tex, VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL, VK_IMAGE_LAYOUT_SHADER_READ_ONLY_OPTIMAL, VK_ACCESS_TRANSFER_WRITE_BIT,
            VK_ACCESS_SHADER_READ_BIT, VK_PIPELINE_STAGE_TRANSFER_BIT, VK_PIPELINE_STAGE_FRAGMENT_SHADER_BIT);
    VkClearValue cv = {{{0, 0, 0, 0}}};
    VkRenderPassBeginInfo rbi = {VK_STRUCTURE_TYPE_RENDER_PASS_BEGIN_INFO, 0, rp, fb, sc, 1, &cv};
    vkCmdBeginRenderPass(c, &rbi, VK_SUBPASS_CONTENTS_INLINE);
    vkCmdBindPipeline(c, VK_PIPELINE_BIND_POINT_GRAPHICS, pipe);
    vkCmdBindDescriptorSets(c, VK_PIPELINE_BIND_POINT_GRAPHICS, pl, 0, 2, ds, 0, 0);
    vkCmdDraw(c, 3, 1, 0, 0);
    vkCmdEndRenderPass(c);
    VkBufferImageCopy oc = {0, 0, 0, {VK_IMAGE_ASPECT_COLOR_BIT, 0, 0, 1}, {0, 0, 0}, {N, 1, 1}};
    vkCmdCopyImageToBuffer(c, rt, VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL, down, 1, &oc);
    CK(vkEndCommandBuffer(c));
    VkSubmitInfo si = {VK_STRUCTURE_TYPE_SUBMIT_INFO, 0, 0, 0, 0, 1, &c};
    CK(vkQueueSubmit(queue, 1, &si, 0)); CK(vkQueueWaitIdle(queue));
    CK(vkMapMemory(dev, downm, 0, (VkDeviceSize)N * opx, 0, &ptr));
    FILE *o = fopen(argv[7], "wb"); fwrite(ptr, 1, (size_t)N * opx, o); fclose(o);
    vkUnmapMemory(dev, downm);
    vkDestroyDevice(dev, 0); vkDestroyInstance(inst, 0);
    return 0;
}
